# MigrationGuard

Detects destructive SQL in database migrations and fails the CI check.

## Features
- Flags DROP TABLE, TRUNCATE, and DELETE/UPDATE without WHERE
- Command line and web interface
- Scan history in SQLite
- Tests, Docker and GitHub Actions

## Run
```
pip install -r requirements.txt
python -m migrationguard.cli check samples/risky.sql
uvicorn migrationguard.web:app
```

## Screenshots
![Web UI](docs/ui.png)
![Failed pull request](docs/blocked-pr.png)

## Limitations
- `DELETE ... WHERE 1=1` is not detected
- It does not fully validate SQL syntax