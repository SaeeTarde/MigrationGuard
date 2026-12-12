from pathlib import Path
import sqlglot

def parse_file(path):
    sql = Path(path).read_text(encoding="utf-8-sig")
    return [s for s in sqlglot.parse(sql, read="mysql") if s]