from migrationguard.parser import parse_sql
from migrationguard.rules import RULES
from migrationguard.validator import syntax_errors


def find_issues(statements):
    return [
        {"location": f"statement {n}", "rule": type(r).__name__,
         "severity": r.severity, "message": r.message,
         "suggestion": r.suggestion, "statement": s.sql(dialect="mysql")}
        for n, s in enumerate(statements, start=1)
        for r in RULES if r.matches(s)
    ]


def check_sql(sql):
    errors = syntax_errors(sql)
    if errors:  # fix syntax first, then check safety
        return errors
    return find_issues(parse_sql(sql))