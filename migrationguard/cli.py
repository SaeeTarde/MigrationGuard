import argparse
import sys

from migrationguard.checker import check_sql
from migrationguard.history import rule_summary, save_scan
from migrationguard.parser import read_file

def check(path):
    issues = check_sql(read_file(path))
    for i in issues:
        print(f"[{i['severity']}] {i['location']}: {i['message']}")
        print(f"    Fix: {i['suggestion']}")
    save_scan(path, [(i["rule"], i["severity"], i["statement"]) for i in issues])
    print(f"{len(issues)} issue(s) found")
    return 1 if issues else 0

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