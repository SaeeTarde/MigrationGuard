from pathlib import Path
import sqlglot

def parse_sql(sql):
    return [s for s in sqlglot.parse(sql, read="mysql") if s]

def parse_file(path):
    return parse_sql(Path(path).read_text(encoding="utf-8-sig"))