import pytest

from migrationguard.checker import check_sql


@pytest.mark.parametrize("sql", [
    "SELEC * FROM users;",
    "DELETE FORM users;",
    "SELECT * FROM TABLE;",
])
def test_reports_bad_syntax(sql):
    assert check_sql(sql)[0]["rule"] == "SyntaxError"


def test_valid_sql_passes():
    assert check_sql("SELECT * FROM users;") == []


def test_safety_rules_still_run():
    assert check_sql("DELETE FROM users;")[0]["rule"] == "DeleteWithoutWhere"