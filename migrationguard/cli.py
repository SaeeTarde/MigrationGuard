import argparse
from migrationguard.parser import parse_file

def main():
    ap = argparse.ArgumentParser(description="Check SQL migrations")
    ap.add_argument("file", help="path to a .sql file")
    args = ap.parse_args()

    for number, statement in enumerate(parse_file(args.file), start=1):
        print(number, type(statement).__name__, "->", statement.sql(dialect="mysql"))

if __name__ == "__main__":
    main()