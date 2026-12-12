import pytest
import sqlglot

from migrationguard import history
from migrationguard.rules import (
    DeleteWithoutWhere,
    DropTable,
    TruncateTable,
    UpdateWithoutWhere,
)

CASES = [
    (DropTable(), "DROP TABLE orders", "DROP VIEW old_orders"),
    (TruncateTable(), "TRUNCATE TABLE logs", "DELETE FROM logs WHERE id = 1"),
    (DeleteWithoutWhere(), "DELETE FROM users", "DELETE FROM users WHERE id = 5"),
    (UpdateWithoutWhere(), "UPDATE users SET active = 0",
     "UPDATE users SET active = 0 WHERE id = 5"),
]


def parse(sql):
    return sqlglot.parse_one(sql, read="mysql")


@pytest.mark.parametrize("rule, unsafe, safe", CASES)
def test_flags_unsafe_sql(rule, unsafe, safe):
    assert rule.matches(parse(unsafe))


@pytest.mark.parametrize("rule, unsafe, safe", CASES)
def test_allows_safe_sql(rule, unsafe, safe):
    assert not rule.matches(parse(safe))


def test_scan_is_saved(tmp_path, monkeypatch):
    monkeypatch.setattr(history, "DB_PATH", tmp_path / "test.db")

    history.save_scan("a.sql", [("DropTable", "HIGH", "DROP TABLE x")])

    assert history.rule_summary() == [("DropTable", 1, 1)]