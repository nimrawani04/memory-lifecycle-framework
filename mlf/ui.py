"""Local browser dashboard for inspecting the MLF engine."""

from __future__ import annotations

import argparse
import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import threading
from typing import Any
import uuid
from urllib.parse import urlparse

if __package__ in (None, ""):
    # Support `python path/to/mlf/ui.py` as well as `python -m mlf.ui`.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from mlf.config import MLFConfig
    from mlf.engine import MemoryLifecycleEngine
    from mlf.models import (
        Claim,
        Experience,
        FactCheckResult,
        FactCheckStatus,
        FactRecord,
    )
    from mlf.storage import SQLiteFactChecker, SQLiteStore
    from mlf.evidence import (
        CompositeFactChecker,
        DirectoryEvidenceProvider,
        EvidenceBundle,
        EvidenceFactChecker,
        EvidenceLoadError,
        HttpEvidenceProvider,
        SQLiteEvidenceProvider,
    )
else:
    from .config import MLFConfig
    from .engine import MemoryLifecycleEngine
    from .models import (
        Claim,
        Experience,
        FactCheckResult,
        FactCheckStatus,
        FactRecord,
    )
    from .storage import SQLiteFactChecker, SQLiteStore
    from .evidence import (
        CompositeFactChecker,
        DirectoryEvidenceProvider,
        EvidenceBundle,
        EvidenceFactChecker,
        EvidenceLoadError,
        HttpEvidenceProvider,
        SQLiteEvidenceProvider,
    )


def _claim_to_dict(claim: Claim | None) -> dict[str, Any] | None:
    if claim is None:
        return None
    return {
        "subject": claim.subject,
        "predicate": claim.predicate,
        "value": claim.value,
        "valid_from": claim.valid_from,
        "valid_until": claim.valid_until,
        "conditions": dict(claim.conditions),
        "source": claim.source,
    }


def _fact_check_to_dict(result: FactCheckResult | None) -> dict[str, Any] | None:
    if result is None:
        return None
    return {
        "status": result.status.value,
        "score": result.score,
        "source": result.source,
        "reason": result.reason,
        "sources": list(result.sources),
    }


class DashboardState:
    """Thread-safe in-memory state exposed by the local dashboard."""

    def __init__(
        self,
        db_path: str = ":memory:",
        evidence_dir: str | None = None,
        evidence_urls: tuple[str, ...] = (),
        evidence_sqlite: tuple[str, ...] = (),
    ) -> None:
        self._lock = threading.RLock()
        self.store = SQLiteStore(db_path, user_id="dashboard-user")
        self.manual_fact_checker = SQLiteFactChecker(self.store)
        providers = []
        if evidence_dir:
            providers.append(DirectoryEvidenceProvider(evidence_dir))
        providers.extend(HttpEvidenceProvider(url) for url in evidence_urls)
        providers.extend(SQLiteEvidenceProvider(path) for path in evidence_sqlite)
        self.evidence_provider = EvidenceBundle(providers) if providers else None
        self.external_fact_checker = EvidenceFactChecker(self.evidence_provider) if self.evidence_provider else None
        if self.evidence_provider is not None:
            self.evidence_provider.refresh()
        self.fact_checker = CompositeFactChecker(
            self.manual_fact_checker,
            *(item for item in (self.external_fact_checker,) if item is not None),
        )
        self.engine = MemoryLifecycleEngine(
            MLFConfig(
                consolidation_interval=1,
                eta_skeptic=0.40,
                max_active_episodes=57,
                max_active_beliefs=300,
            ),
            user_id="dashboard-user",
            fact_checker=self.fact_checker,
            store=self.store,
        )
        self.user_messages: list[dict[str, Any]] = self.store.load_messages()
        if self.engine.active_episodes and self.fact_checker.records():
            self.engine.recheck_pending()
            self._refresh_message_checks("startup_recheck")
            self.store.save_messages(self.user_messages)

    def add_fact(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            claim = self._claim_from_payload(payload, require_value=True)
            status = FactCheckStatus(str(payload.get("status", "supported")))
            if status == FactCheckStatus.UNKNOWN:
                raise ValueError("A dashboard fact must be supported or contradicted")
            source = str(payload.get("source") or "dashboard-user")
            record = self.fact_checker.add(claim, status, source)
            recheck = self.engine.recheck_pending()
            for message in self.user_messages:
                message_claim = self._claim_from_message(message)
                if message_claim is None:
                    continue
                if message_claim.proposition_key == claim.proposition_key:
                    checked = self.fact_checker.check(
                        claim,
                        self.engine.active_episodes,
                        self.engine.active_beliefs,
                    )
                    message["fact_check"] = _fact_check_to_dict(checked)
                    message["events"] = list(message.get("events", []))
                    message["events"].append("pending_recheck")
            self.store.save_messages(self.user_messages)
            return {"fact": self._fact_record(record), "state": self.snapshot()}

    def reload_evidence(self) -> dict[str, Any]:
        with self._lock:
            if self.evidence_provider is None:
                raise ValueError("no external evidence source is configured")
            records = self.evidence_provider.refresh()
            self.engine.recheck_pending()
            self._refresh_message_checks("evidence_reloaded")
            self.store.save_messages(self.user_messages)
            return {
                "reloaded_records": len(records),
                "state": self.snapshot(),
            }

    def add_message(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            content = str(payload.get("content") or "").strip()
            if not content:
                raise ValueError("message content is required")
            claim = self._claim_from_payload(payload, require_value=False)
            salience = float(payload.get("salience", 1.0))
            experience = Experience(
                content=content,
                salience=salience,
                claim=claim,
                source=str(payload.get("source") or "user-message"),
                user_id="dashboard-user",
            )
            result = self.engine.ingest(experience)
            fact_check = result.fact_checks[-1] if result.fact_checks else None
            message = {
                "message_id": str(uuid.uuid4()),
                "episode_id": result.episode_id,
                "time": result.time,
                "content": content,
                "claim": _claim_to_dict(claim),
                "salience": salience,
                "fact_check": _fact_check_to_dict(fact_check),
                "conflicts": [
                    {
                        "type": conflict.conflict_type.value,
                        "score": conflict.score,
                        "reason": conflict.reason,
                    }
                    for conflict in result.conflicts
                ],
                "created_belief_ids": result.created_belief_ids,
                "retired_belief_ids": result.retired_belief_ids,
                "events": [event.event_type for event in result.events],
            }
            self.user_messages.append(message)
            self.store.save_messages(self.user_messages)
            return {"message": message, "state": self.snapshot()}

    def reset(self) -> dict[str, Any]:
        with self._lock:
            self.store.clear_user()
            self.manual_fact_checker = SQLiteFactChecker(self.store)
            self.external_fact_checker = EvidenceFactChecker(self.evidence_provider) if self.evidence_provider else None
            self.fact_checker = CompositeFactChecker(
                self.manual_fact_checker,
                *(item for item in (self.external_fact_checker,) if item is not None),
            )
            self.engine = MemoryLifecycleEngine(
                MLFConfig(consolidation_interval=1, eta_skeptic=0.40),
                user_id="dashboard-user",
                fact_checker=self.fact_checker,
                store=self.store,
            )
            self.user_messages.clear()
            return self.snapshot()

    def close(self) -> None:
        with self._lock:
            self.store.close()

    def _refresh_message_checks(self, event_name: str) -> None:
        for message in self.user_messages:
            claim = self._claim_from_message(message)
            if claim is None:
                continue
            checked = self.fact_checker.check(
                claim,
                self.engine.active_episodes,
                self.engine.active_beliefs,
            )
            message["fact_check"] = _fact_check_to_dict(checked)
            message["events"] = list(message.get("events", []))
            message["events"].append(event_name)

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "time": self.engine.clock,
                "facts": [self._fact_record(record) for record in self.fact_checker.records()],
                # Keep the original field for existing dashboard clients; new
                # clients should use evidence_sources for all connector types.
                "evidence_directory": (
                    self.evidence_provider.locations()[0]
                    if self.evidence_provider is not None
                    else None
                ),
                "evidence_sources": (
                    self.evidence_provider.locations()
                    if self.evidence_provider is not None
                    else []
                ),
                "evidence_records": (
                    len(self.evidence_provider.records())
                    if self.evidence_provider is not None
                    else 0
                ),
                "evidence_errors": (
                    list(self.evidence_provider.last_errors)
                    if self.evidence_provider is not None
                    else []
                ),
                "beliefs": [
                    {
                        "id": belief.belief_id,
                        "content": belief.content,
                        "confidence": belief.confidence,
                        "status": belief.status.value,
                        "created_at": belief.created_at,
                        "last_updated": belief.last_updated,
                        "evidence_count": len(belief.evidence_ids),
                        "revision_count": belief.revision_count,
                        "claim": _claim_to_dict(belief.claim),
                    }
                    for belief in self.engine.active_beliefs
                ],
                "user_messages": list(reversed(self.user_messages[-100:])),
                "events": [
                    {
                        "time": event.time,
                        "type": event.event_type,
                        "entity_id": event.entity_id,
                        "details": event.details,
                    }
                    for event in reversed(self.engine.events[-100:])
                ],
            }

    @staticmethod
    def _fact_record(record: FactRecord) -> dict[str, Any]:
        return {
            "claim": _claim_to_dict(record.claim),
            "status": record.status.value,
            "source": record.source,
        }

    @staticmethod
    def _claim_from_payload(payload: dict[str, Any], *, require_value: bool) -> Claim | None:
        subject = str(payload.get("subject") or "").strip()
        predicate = str(payload.get("predicate") or "").strip()
        value = str(payload.get("value") or "").strip()
        fields = (subject, predicate, value)
        if not any(fields):
            if require_value:
                raise ValueError("subject, predicate, and value are required")
            return None
        if not subject or not predicate or (require_value and not value):
            raise ValueError("subject, predicate, and value must all be provided")
        return Claim(
            subject=subject,
            predicate=predicate,
            value=value,
            valid_from=DashboardState._optional_int(payload.get("valid_from")),
            valid_until=DashboardState._optional_int(payload.get("valid_until")),
            source=str(payload.get("source") or "dashboard-user"),
        )

    @staticmethod
    def _optional_int(value: Any) -> int | None:
        if value is None or str(value).strip() == "":
            return None
        return int(value)

    @staticmethod
    def _claim_from_message(message: dict[str, Any]) -> Claim | None:
        payload = message.get("claim")
        if not payload:
            return None
        return Claim(
            subject=str(payload["subject"]),
            predicate=str(payload["predicate"]),
            value=str(payload["value"]),
            valid_from=DashboardState._optional_int(payload.get("valid_from")),
            valid_until=DashboardState._optional_int(payload.get("valid_until")),
            conditions=tuple(
                (str(key), str(value))
                for key, value in (payload.get("conditions") or {}).items()
            ),
            source=payload.get("source"),
        )


class DashboardHandler(BaseHTTPRequestHandler):
    """HTTP/API handler for the dashboard."""

    server: "DashboardServer"

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/":
            self._send_html(DASHBOARD_HTML)
        elif path == "/api/state":
            self._send_json(self.server.dashboard.snapshot())
        else:
            self._send_error(HTTPStatus.NOT_FOUND, "route not found")

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        try:
            payload = self._read_json()
            if path == "/api/facts":
                response = self.server.dashboard.add_fact(payload)
            elif path == "/api/evidence/reload":
                response = self.server.dashboard.reload_evidence()
            elif path == "/api/messages":
                response = self.server.dashboard.add_message(payload)
            elif path == "/api/reset":
                response = {"state": self.server.dashboard.reset()}
            else:
                self._send_error(HTTPStatus.NOT_FOUND, "route not found")
                return
            self._send_json(response)
        except (TypeError, ValueError, KeyError) as error:
            self._send_error(HTTPStatus.BAD_REQUEST, str(error))
        except Exception as error:  # pragma: no cover - defensive HTTP boundary
            self._send_error(HTTPStatus.INTERNAL_SERVER_ERROR, str(error))

    def log_message(self, format: str, *args: Any) -> None:
        print(f"[MLF dashboard] {format % args}")

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        payload = json.loads(body.decode("utf-8") or "{}")
        if not isinstance(payload, dict):
            raise ValueError("JSON body must be an object")
        return payload

    def _send_json(self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, payload: str) -> None:
        body = payload.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_error(self, status: HTTPStatus, message: str) -> None:
        self._send_json({"error": message, "status": status.value}, status)


class DashboardServer(ThreadingHTTPServer):
    def __init__(self, address: tuple[str, int], dashboard: DashboardState):
        super().__init__(address, DashboardHandler)
        self.dashboard = dashboard


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local MLF dashboard")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument(
        "--db",
        default=str(Path(__file__).resolve().parents[1] / "mlf.sqlite3"),
        help="SQLite database path (default: MLF/mlf.sqlite3)",
    )
    parser.add_argument(
        "--evidence-dir",
        default=str(Path(__file__).resolve().parents[1] / "evidence"),
        help="Structured JSON/JSONL evidence directory",
    )
    parser.add_argument(
        "--evidence-url",
        action="append",
        default=[],
        help="HTTP JSON/JSONL evidence endpoint; may be repeated",
    )
    parser.add_argument(
        "--evidence-sqlite",
        action="append",
        default=[],
        help="Read-only SQLite evidence database; may be repeated",
    )
    args = parser.parse_args()
    dashboard = DashboardState(args.db, args.evidence_dir, tuple(args.evidence_url), tuple(args.evidence_sqlite))
    server = DashboardServer((args.host, args.port), dashboard)
    print(f"MLF dashboard running at http://{args.host}:{args.port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping MLF dashboard.")
    finally:
        server.server_close()
        dashboard.close()


DASHBOARD_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MLF Memory Dashboard</title>
<style>
:root { --bg:#f4f7fb; --ink:#182230; --muted:#667085; --line:#dbe3ef; --card:#fff; --blue:#2563eb; --green:#15803d; --amber:#b45309; --red:#b91c1c; --purple:#7c3aed; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--ink); font:14px/1.45 Inter,Segoe UI,Arial,sans-serif; }
header { padding:24px 28px 18px; background:#10233f; color:#fff; }
header h1 { margin:0 0 4px; font-size:25px; }
header p { margin:0; color:#c5d4ec; }
.toolbar { display:flex; gap:10px; align-items:center; padding:14px 28px; background:#fff; border-bottom:1px solid var(--line); }
.toolbar .status { margin-left:auto; color:var(--muted); }
main { padding:20px 28px 34px; }
.grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:16px; align-items:start; }
.panel { background:var(--card); border:1px solid var(--line); border-radius:14px; box-shadow:0 3px 12px #10233f0b; overflow:hidden; }
.panel h2 { margin:0; padding:15px 16px; border-bottom:1px solid var(--line); font-size:17px; }
.panel .body { padding:14px 16px; }
.count { color:var(--muted); font-size:12px; font-weight:400; }
form { display:grid; gap:8px; margin-bottom:14px; }
input,select,button,textarea { font:inherit; }
input,select { width:100%; padding:8px 9px; border:1px solid #cbd5e1; border-radius:8px; background:#fff; }
button { border:0; border-radius:8px; padding:8px 11px; cursor:pointer; background:var(--blue); color:#fff; font-weight:600; }
button.secondary { background:#e8eef8; color:#243b5a; }
button.danger { background:#fee2e2; color:#991b1b; }
.form-title { color:#344054; font-weight:700; margin:0 0 2px; }
.two { display:grid; grid-template-columns:1fr 1fr; gap:8px; }
.item { padding:11px 0; border-bottom:1px solid #edf1f6; }
.item:last-child { border-bottom:0; }
.item strong { display:block; margin-bottom:3px; }
.meta { color:var(--muted); font-size:12px; }
.pill { display:inline-block; padding:2px 7px; border-radius:999px; font-size:11px; font-weight:700; margin-right:4px; }
.supported,.active { background:#dcfce7; color:var(--green); }
.contradicted,.doubted { background:#fee2e2; color:var(--red); }
.unknown { background:#fef3c7; color:var(--amber); }
.retired { background:#ede9fe; color:#6d28d9; }
.bar { height:9px; background:#e8edf5; border-radius:99px; overflow:hidden; margin:7px 0 5px; }
.bar span { display:block; height:100%; background:linear-gradient(90deg,#f59e0b,#22c55e); border-radius:99px; }
.empty { color:var(--muted); padding:14px 0; }
.message { border-left:3px solid var(--purple); padding-left:10px; }
.eventlog { margin-top:16px; }
.eventlog pre { white-space:pre-wrap; max-height:220px; overflow:auto; background:#101827; color:#d1e4ff; padding:12px; border-radius:9px; font-size:11px; }
.notice { padding:10px 12px; background:#eff6ff; color:#1e40af; border:1px solid #bfdbfe; border-radius:8px; margin-bottom:12px; font-size:12px; }
@media (max-width:1050px) { .grid { grid-template-columns:1fr; } .toolbar .status { margin-left:0; } .toolbar { flex-wrap:wrap; } }
</style>
</head>
<body>
<header><h1>Memory Lifecycle Framework</h1><p>Inspect fact verification, belief confidence, user messages, and lifecycle transitions in one local dashboard.</p></header>
<div class="toolbar"><button class="secondary" onclick="refresh()">Refresh</button><button class="secondary" onclick="reloadEvidence()">Reload evidence</button><button class="danger" onclick="resetDashboard()">Reset dashboard</button><span class="status" id="status">Connecting...</span></div>
<main>
<div class="grid">
<section class="panel"><h2>Facts &amp; evidence <span class="count" id="fact-count"></span></h2><div class="body">
<div class="notice">Facts may come from the manual registry or structured JSON/JSONL evidence sources. Conflicting sources never promote a belief.</div>
<form id="fact-form"><div class="form-title">Add trusted or contradicted fact</div>
<div class="two"><input name="subject" placeholder="Subject" required><input name="predicate" placeholder="Predicate" required></div>
<input name="value" placeholder="Value" required>
<div class="two"><input name="valid_from" type="number" placeholder="Valid from (optional)"><input name="valid_until" type="number" placeholder="Valid until (optional)"></div>
<div class="two"><select name="status"><option value="supported">Supported</option><option value="contradicted">Contradicted</option></select><input name="source" placeholder="Source" value="dashboard-user"></div>
<button type="submit">Add fact</button></form>
<div id="facts"></div></div></section>

<section class="panel"><h2>Beliefs <span class="count" id="belief-count"></span></h2><div class="body">
<div class="notice">Beliefs are durable claims created only when the transition verifier and fact checker allow crystallization.</div>
<div id="beliefs"></div></div></section>

<section class="panel"><h2>User messages <span class="count" id="message-count"></span></h2><div class="body">
<div class="notice">A message creates a candidate claim, not a fact. Fill in all three claim fields to make it re-checkable. It stays pending until a matching supported fact is added; plain text messages remain episodic only.</div>
<form id="message-form"><div class="form-title">Submit a message</div>
<input name="content" placeholder="Message content" required>
<div class="two"><input name="subject" placeholder="Claim subject (optional)"><input name="predicate" placeholder="Claim predicate (optional)"></div>
<input name="value" placeholder="Claim value (optional)">
<div class="two"><input name="valid_from" type="number" placeholder="Valid from"><input name="salience" type="number" min="0" max="1" step="0.05" value="1.0"></div>
<button type="submit">Process message</button></form>
<div id="messages"></div></div></section>
</div>
<section class="panel eventlog"><h2>Lifecycle event log</h2><div class="body"><pre id="events">Loading...</pre></div></section>
</main>
<script>
const esc = value => String(value ?? '').replace(/[&<>'"]/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[ch]));
const claimText = claim => claim ? `${esc(claim.subject)} / ${esc(claim.predicate)} / ${esc(claim.value)}` : 'No structured claim';
const pill = status => `<span class="pill ${esc(status)}">${esc(status)}</span>`;
function render(state) {
  document.getElementById('status').textContent = `Logical time: ${state.time} · evidence records: ${state.evidence_records} · Auto-refresh is manual`;
  document.getElementById('fact-count').textContent = `(${state.facts.length})`;
  document.getElementById('belief-count').textContent = `(${state.beliefs.length})`;
  document.getElementById('message-count').textContent = `(${state.user_messages.length})`;
  document.getElementById('facts').innerHTML = state.facts.length ? state.facts.map(item => `<div class="item"><strong>${claimText(item.claim)}</strong>${pill(item.status)}<span class="meta">source: ${esc(item.source)}</span></div>`).join('') : '<div class="empty">No facts or evidence records loaded. Add one above or place JSON/JSONL records in the evidence directory.</div>';
  document.getElementById('beliefs').innerHTML = state.beliefs.length ? state.beliefs.map(item => { const pct = Math.round(item.confidence * 100); return `<div class="item"><strong>${esc(item.content)}</strong>${pill(item.status)}<span class="meta">confidence: ${pct}% · evidence: ${item.evidence_count} · revisions: ${item.revision_count}</span><div class="bar"><span style="width:${pct}%"></span></div><span class="meta">${claimText(item.claim)}</span></div>`; }).join('') : '<div class="empty">No durable beliefs yet.</div>';
  document.getElementById('messages').innerHTML = state.user_messages.length ? state.user_messages.map(item => { const fc = item.fact_check ? `${pill(item.fact_check.status)}<span class="meta">${esc(item.fact_check.source)}: ${esc(item.fact_check.reason)}</span>` : '<span class="meta">No structured claim / fact check</span>'; const conflicts = item.conflicts.length ? `<div class="meta">conflicts: ${item.conflicts.map(x => esc(x.type)).join(', ')}</div>` : ''; return `<div class="item message"><strong>t=${item.time}: ${esc(item.content)}</strong><div class="meta">salience: ${item.salience} · ${claimText(item.claim)}</div><div>${fc}</div>${conflicts}<div class="meta">events: ${item.events.map(esc).join(', ') || 'none'}</div></div>`; }).join('') : '<div class="empty">No messages submitted yet.</div>';
  document.getElementById('events').textContent = state.events.length ? state.events.map(e => `t=${e.time} ${e.type} ${e.entity_id} ${JSON.stringify(e.details)}`).join('\n') : 'No lifecycle events yet.';
}
async function refresh() { const response = await fetch('/api/state'); const data = await response.json(); render(data); }
async function post(path, payload) { const response = await fetch(path, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)}); const data = await response.json(); if (!response.ok) throw new Error(data.error || 'Request failed'); return data; }
function formPayload(form) { return Object.fromEntries(new FormData(form).entries()); }
document.getElementById('fact-form').addEventListener('submit', async event => { event.preventDefault(); try { const data = await post('/api/facts', formPayload(event.target)); render(data.state); event.target.reset(); event.target.source.value = 'dashboard-user'; } catch (error) { alert(error.message); } });
document.getElementById('message-form').addEventListener('submit', async event => { event.preventDefault(); try { const data = await post('/api/messages', formPayload(event.target)); render(data.state); event.target.reset(); event.target.salience.value = '1.0'; } catch (error) { alert(error.message); } });
async function resetDashboard() { if (!confirm('Clear facts, beliefs, messages, and events?')) return; const data = await post('/api/reset', {}); render(data.state); }
async function reloadEvidence() { try { const data = await post('/api/evidence/reload', {}); render(data.state); alert(`Reloaded ${data.reloaded_records} evidence records.`); } catch (error) { alert(error.message); } }
refresh().catch(error => { document.getElementById('status').textContent = error.message; });
</script>
</body></html>"""


if __name__ == "__main__":
    main()
