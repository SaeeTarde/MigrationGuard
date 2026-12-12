import argparse
import sys

from migrationguard.parser import parse_file
from migrationguard.rules import RULES


def main():
    ap = argparse.ArgumentParser(description="Check SQL migrations")
    ap.add_argument("file", help="path to a .sql file")
    args = ap.parse_args()

    found = 0
    for number, statement in enumerate(parse_file(args.file), start=1):
        for rule in RULES:
            if rule.matches(statement):
                found += 1
                print(f"[{rule.severity}] statement {number}: {rule.message}")
                print(f"    Fix: {rule.suggestion}")

    print(f"{found} issue(s) found")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()