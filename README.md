# MigrationGuard

A safety checker for SQL migration files. It validates the syntax, looks for destructive statements, and fails the CI check so a risky migration is noticed before it reaches a database.

## The problem

Database changes are written as SQL migration files. One missing `WHERE` can wipe a table, and a reviewer can easily miss it.

```sql
DELETE FROM users WHERE id = 5;   -- removes one user (intended)
DELETE FROM users;                -- removes every user
```

MigrationGuard reads the file **without running it** (static analysis), explains the danger, suggests a safer option and returns a non-zero exit code so GitHub Actions can fail the check.

## Features

- **Syntax validation** for MySQL using `sqlfluff`, with line numbers
- **Four safety rules:** `DROP TABLE`, `TRUNCATE`, `DELETE` without `WHERE`, `UPDATE` without `WHERE`
- **Command line tool** with `check` and `history` commands
- **Web interface and REST API** built with FastAPI
- **Scan history** stored in SQLite
- **14 automated tests** with pytest
- **Docker image** for the command line checker
- **GitHub Actions pipeline** that runs tests, builds the image and checks every migration

## How it works

```mermaid
flowchart TD
    A["SQL input (file or web page)"] --> B{"Syntax valid?<br/>(sqlfluff, MySQL)"}
    B -- No --> C["Report SyntaxError<br/>with line number"]
    B -- Yes --> D["Parse into statements<br/>(sqlglot)"]
    D --> E["Apply every safety rule<br/>to every statement"]
    E --> F{"Any issue?"}
    C --> G["FAILED<br/>exit code 1"]
    F -- Yes --> G
    F -- No --> H["PASSED<br/>exit code 0"]
    G --> I[("Save scan in SQLite")]
    H --> I
```

Syntax is checked first. Safety findings appear once the syntax is fixed.

## Architecture

The command line and the web app are two entry points that share one checking engine.

```mermaid
flowchart LR
    CLI["cli.py<br/>(terminal / CI)"] --> CHK["checker.py<br/>check_sql()"]
    WEB["web.py + index.html<br/>(FastAPI)"] --> CHK
    CHK --> VAL["validator.py<br/>syntax check"]
    CHK --> PAR["parser.py<br/>SQL to objects"]
    PAR --> RUL["rules.py<br/>4 safety rules"]
    CLI --> HIS["history.py"]
    WEB --> HIS
    HIS --> DB[("SQLite<br/>migrationguard.db")]
```

`check_sql()` only returns results. The command line and web app decide how to show and save them, which is why both can reuse it.

### Rule design

```mermaid
classDiagram
    class Rule {
        <<abstract>>
        +severity
        +message
        +suggestion
        +matches(statement) bool
    }
    Rule <|-- DropTable
    Rule <|-- TruncateTable
    Rule <|-- DeleteWithoutWhere
    Rule <|-- UpdateWithoutWhere
```

Each rule is a small class with its own `matches()` method. To add a rule, create a class and add it to the `RULES` list. The checking loop does not change.

| Rule | Detects | Suggested fix |
|---|---|---|
| `DropTable` | `DROP TABLE orders` | Back up or rename the table first |
| `TruncateTable` | `TRUNCATE TABLE logs` | Back up, or use `DELETE` with `WHERE` |
| `DeleteWithoutWhere` | `DELETE FROM users` | Add a `WHERE` condition |
| `UpdateWithoutWhere` | `UPDATE users SET active = 0` | Add a `WHERE` condition |

## CI/CD workflow

The workflow in `.github/workflows/check.yml` runs on every push and pull request to `main`.

```mermaid
flowchart TD
    A["Push or pull request to main"] --> B["Runner: checkout code,<br/>set up Python, install packages"]
    B --> C["Run pytest"]
    C --> D["Build Docker image"]
    D --> E["Run the image on every<br/>migrations/*.sql file"]
    E --> F{"Every file exit code 0?"}
    F -- Yes --> G["Green check"]
    F -- No --> H["Red check"]
    C -. fails .-> H
    D -. fails .-> H
```

The Docker step uses a loop, so every bad file is reported instead of stopping at the first one.

> A red check only warns by default. To block merging, turn on **branch protection** and make the `check` job required (Settings, Branches).

## Tech stack

| Technology | Used for |
|---|---|
| Python 3.11 | Application logic |
| sqlfluff | MySQL syntax validation |
| sqlglot | Parsing SQL into syntax trees |
| argparse | Command line interface |
| SQLite | Scan history |
| FastAPI, Pydantic, Uvicorn | REST API and request validation |
| HTML, CSS, JavaScript | Web page |
| pytest | Tests |
| Docker | Packaging the checker |
| GitHub Actions | Continuous integration |

## Project structure

```
migrationguard/
├── .github/workflows/check.yml   CI pipeline
├── migrationguard/
│   ├── validator.py              syntax validation
│   ├── parser.py                 read file, parse SQL
│   ├── rules.py                  safety rules
│   ├── checker.py                runs validation, then rules
│   ├── cli.py                    command line interface
│   ├── web.py                    FastAPI app
│   ├── history.py                SQLite storage
│   └── static/index.html         web page
├── migrations/                   SQL files checked by CI
├── samples/                      safe.sql and risky.sql
├── tests/                        test_rules.py, test_syntax.py
├── Dockerfile
├── .dockerignore
└── requirements.txt
```

## Getting started

```bash
git clone https://github.com/SaeeTarde/MigrationGuard.git
cd MigrationGuard
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
```

### Command line

```bash
python -m migrationguard.cli check samples/risky.sql
python -m migrationguard.cli check samples/safe.sql
python -m migrationguard.cli history
```

Example output:

```
[HIGH] statement 1: DELETE has no WHERE clause.
    Fix: Add a WHERE condition.
[HIGH] statement 3: DROP TABLE removes the table and its data.
    Fix: Back up or rename the table first.
2 issue(s) found
```

For invalid SQL:

```
[HIGH] line 1: Invalid SQL near: SELECT * FROM TABLE;
    Fix: Check spelling, commas, brackets and reserved words.
```

| Exit code | Meaning |
|---|---|
| 0 | No issues found |
| 1 | Syntax error or risky SQL found |

### Web interface

```bash
uvicorn migrationguard.web:app --reload
```

Open `http://127.0.0.1:8000`. API documentation is at `/docs`.

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Web page |
| `/scan` | POST | Check submitted SQL |
| `/history` | GET | Last 10 scans |

Example request:

```json
POST /scan
{"sql": "DELETE FROM users;"}
```

An empty `sql` value returns `400`, and a missing `sql` field returns `422`. Syntax errors are returned as normal findings.

### Docker

```bash
docker build -t migrationguard .
docker run --rm migrationguard check samples/risky.sql
```

The image runs the command line checker. It does not start the web server. History saved inside a container is lost when the container is removed.

### Tests

```bash
python -m pytest -v
```

14 tests cover each rule on safe and unsafe SQL, syntax errors, and saving history.

## Database

Two tables linked by a foreign key. One scan can have many findings.

```mermaid
erDiagram
    scans ||--o{ findings : has
    scans {
        int id PK
        text file_name
        text scanned_at
        text status
    }
    findings {
        int id PK
        int scan_id FK
        text rule_name
        text severity
        text statement
    }
```

Queries use `?` placeholders, so input cannot be run as SQL.

## Screenshots

**Web interface**

![Web UI](docs/ui.png)

**Pull request with a failed check**

![Failed pull request](docs/blocked-pr.png)

## Limitations

- It never connects to a database or runs SQL. It cannot tell whether a table or column exists.
- Syntax validation is not complete. For example, an extra comma in `SELECT a, FROM t` is not reported.
- `DELETE ... WHERE 1=1` is not detected, because a `WHERE` clause exists.
- `DROP DATABASE` and `ALTER TABLE ... DROP COLUMN` are not covered by a rule yet.
- Only the MySQL dialect is supported, and every finding has `HIGH` severity.
- The web app runs locally, has no login and is not deployed.

## Future improvements

- Detect always-true conditions such as `WHERE 1=1`
- Add rules for `DROP DATABASE` and `DROP COLUMN`
- Validate against a temporary MySQL database in CI
- Severity levels, with the build failing only on `HIGH`
- A `--dialect` option for PostgreSQL and SQLite
- Check only the files changed in a pull request
