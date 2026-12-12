import argparse
import sys

from migrationguard.history import rule_summary, save_scan
from migrationguard.parser import parse_file
from migrationguard.rules import RULES


def check(path):
    findings = []
    for number, statement in enumerate(parse_file(path), start=1):
        for rule in RULES:
            if rule.matches(statement):
                print(f"[{rule.severity}] statement {number}: {rule.message}")
                print(f"    Fix: {rule.suggestion}")
                findings.append((type(rule).__name__, rule.severity,
                                 statement.sql(dialect="mysql")))

    save_scan(path, findings)
    print(f"{len(findings)} issue(s) found")
    return 1 if findings else 0


def main():
    ap = argparse.ArgumentParser(description="Check SQL migrations")
    commands = ap.add_subparsers(dest="command", required=True)
    commands.add_parser("check").add_argument("file")
    commands.add_parser("history")
    args = ap.parse_args()

    if args.command == "check":
        sys.exit(check(args.file))

    for name, total, files in rule_summary():
        print(f"{name}: {total} finding(s) in {files} file(s)")


if __name__ == "__main__":
    main()