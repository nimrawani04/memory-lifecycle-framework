# Structured evidence directory

The dashboard loads `.json` and `.jsonl` files from this directory at startup.
Use `--evidence-dir <path>` to point the dashboard at another directory.

Each record must contain a structured claim and a status:

```json
{
  "subject": "server",
  "predicate": "port",
  "value": "8080",
  "status": "supported",
  "source": "operations-db",
  "score": 1.0,
  "valid_from": 0,
  "valid_until": 10,
  "conditions": {"environment": "production"}
}
```

Allowed statuses are `supported`, `contradicted`, and `unknown`. A source
record marked `unknown` never promotes a claim. If multiple configured sources
disagree, the composite checker returns `conflicting_source`, which is not
allowed to crystallize a belief.

JSON files may contain one object or an array. JSONL files contain one object
per line; blank lines are ignored. UTF-8 files with a Windows BOM are accepted.
Reload is atomic: malformed files leave the last valid provider snapshot
active.

## SQLite evidence source

The dashboard can read a read-only SQLite database with:

```powershell
python -m mlf.ui --evidence-sqlite .\evidence\operations.sqlite3
```

The default table name is `facts` and must contain these columns:

```text
subject, predicate, value, status, source, score,
valid_from, valid_until, conditions_json
```

`source`, `score`, and `conditions_json` are optional. `conditions_json` is a
JSON object. The provider never writes to the source database.

## HTTP evidence source

The dashboard can read a JSON or JSONL HTTP endpoint with:

```powershell
python -m mlf.ui --evidence-url http://127.0.0.1:8080/facts
```

Repeat `--evidence-url` or `--evidence-sqlite` to compose multiple sources.
If sources disagree, the result is `conflicting_source` and the claim cannot
crystallize into a durable belief.
