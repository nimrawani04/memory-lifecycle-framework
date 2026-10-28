import json
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
import unittest

from mlf.adapters import (
    HTTPAdapterError,
    HttpJSONContradictionVerifier,
    HttpJSONEmbedder,
    HttpJSONSynthesizer,
)
from mlf.models import Claim, ConflictType, Episode


@contextmanager
def json_server(status=200, payload=None, raw_body=None):
    requests = []
    if raw_body is None:
        raw_body = json.dumps(payload).encode("utf-8")
    elif isinstance(raw_body, str):
        raw_body = raw_body.encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802
            length = int(self.headers.get("Content-Length", "0"))
            requests.append(
                {
                    "path": self.path,
                    "headers": dict(self.headers),
                    "payload": json.loads(self.rfile.read(length)),
                }
            )
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw_body)))
            self.end_headers()
            self.wfile.write(raw_body)

        def log_message(self, *_args):
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/model", requests
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


class HTTPAdapterTests(unittest.TestCase):
    def test_embedder_posts_openai_shape_and_normalizes_vector(self):
        with json_server(payload={"data": [{"embedding": [3, 4]}]}) as (
            url,
            requests,
        ):
            embedder = HttpJSONEmbedder(
                url,
                "embedding-model",
                headers={"X-Test-Header": "present"},
            )
            vector = embedder.embed("hello world")

        self.assertEqual(vector, (0.6, 0.8))
        self.assertEqual(requests[0]["payload"], {"model": "embedding-model", "input": "hello world"})
        self.assertEqual(requests[0]["headers"]["X-Test-Header"], "present")

    def test_embedder_rejects_malformed_vector_as_schema_error(self):
        with json_server(payload={"embedding": [1, "not-a-number"]}) as (url, _):
            with self.assertRaisesRegex(HTTPAdapterError, "schema adapter error") as context:
                HttpJSONEmbedder(url, "embedding-model").embed("hello")

        self.assertEqual(context.exception.kind, HTTPAdapterError.SCHEMA)

    def test_embedder_parses_direct_embedding_shape(self):
        with json_server(payload={"embedding": [0, 5]}) as (url, _):
            vector = HttpJSONEmbedder(url, "embedding-model").embed("hello")

        self.assertEqual(vector, (0.0, 1.0))

    def test_synthesizer_posts_episode_cluster_and_builds_claim(self):
        episode = Episode(
            experience_id="episode-1",
            content="The service runs on port 8080",
            salience=0.9,
            created_at=4,
            last_retrieved=5,
            last_decay_at=4,
            reinforcement_count=2,
            embedding=(1.0, 0.0),
            claim=Claim("service", "port", "8080"),
            source="test",
            user_id="user-1",
        )
        response_claim = {
            "subject": "service",
            "predicate": "port",
            "value": "8080",
            "valid_from": 4,
            "valid_until": 10,
            "conditions": {"environment": "production"},
            "source": "remote-model",
        }
        with json_server(
            payload={"content": "service port 8080", "claim": response_claim}
        ) as (url, requests):
            content, claim = HttpJSONSynthesizer(url, "synthesis-model").synthesize(
                [episode]
            )

        self.assertEqual(content, "service port 8080")
        self.assertIsNotNone(claim)
        self.assertEqual(claim.valid_from, 4)
        self.assertEqual(claim.valid_until, 10)
        self.assertEqual(claim.condition_map, {"environment": "production"})
        self.assertEqual(claim.source, "remote-model")
        self.assertEqual(requests[0]["payload"]["model"], "synthesis-model")
        self.assertEqual(
            requests[0]["payload"]["cluster"][0]["claim"],
            {"subject": "service", "predicate": "port", "value": "8080"},
        )

    def test_synthesizer_rejects_malformed_claim(self):
        with json_server(
            payload={"content": "a result", "claim": {"subject": "service"}}
        ) as (url, _):
            with self.assertRaisesRegex(HTTPAdapterError, "schema adapter error") as context:
                HttpJSONSynthesizer(url).synthesize([])

        self.assertEqual(context.exception.kind, HTTPAdapterError.SCHEMA)

    def test_contradiction_verifier_parses_conflict_result(self):
        old_claim = Claim("service", "port", "8080")
        new_claim = Claim("service", "port", "9090", valid_from=5)
        with json_server(
            payload={
                "conflict_type": "dynamic_update",
                "score": 0.75,
                "related": True,
                "reason": "the newer claim changes the port",
            }
        ) as (url, requests):
            result = HttpJSONContradictionVerifier(
                url,
                model="verifier-model",
            ).verify(new_claim, old_claim)

        self.assertEqual(result.conflict_type, ConflictType.DYNAMIC_UPDATE)
        self.assertEqual(result.score, 0.75)
        self.assertTrue(result.related)
        self.assertEqual(requests[0]["payload"]["new_claim"]["valid_from"], 5)
        self.assertEqual(requests[0]["payload"]["old_claim"]["value"], "8080")

    def test_http_error_does_not_expose_headers_or_body(self):
        secret = "super-secret-token"
        with json_server(status=503, raw_body=secret) as (url, _):
            with self.assertRaises(HTTPAdapterError) as context:
                HttpJSONEmbedder(
                    url,
                    "embedding-model",
                    headers={"Authorization": f"Bearer {secret}"},
                ).embed("hello")

        self.assertEqual(context.exception.kind, HTTPAdapterError.HTTP)
        self.assertEqual(context.exception.status, 503)
        self.assertNotIn(secret, str(context.exception))

    def test_invalid_json_and_url_have_distinct_error_categories(self):
        with json_server(raw_body="not-json") as (url, _):
            with self.assertRaises(HTTPAdapterError) as json_context:
                HttpJSONEmbedder(url, "embedding-model").embed("hello")
        with self.assertRaises(HTTPAdapterError) as url_context:
            HttpJSONEmbedder("not-a-url", "embedding-model").embed("hello")

        self.assertEqual(json_context.exception.kind, HTTPAdapterError.JSON)
        self.assertEqual(url_context.exception.kind, HTTPAdapterError.URL)


if __name__ == "__main__":
    unittest.main()
