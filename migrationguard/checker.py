from migrationguard.rules import RULES

def find_issues(statements):
    return [
        {"number": n, "rule": type(r).__name__, "severity": r.severity,
         "message": r.message, "suggestion": r.suggestion,
         "statement": s.sql(dialect="mysql")}
        for n, s in enumerate(statements, start=1)
        for r in RULES if r.matches(s)
    ]