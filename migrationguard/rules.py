from abc import ABC, abstractmethod
from sqlglot import exp


class Rule(ABC):
    severity = "HIGH"
    message = ""
    suggestion = ""

    @abstractmethod
    def matches(self, statement) -> bool:
        ...


class DropTable(Rule):
    message = "DROP TABLE removes the table and its data."
    suggestion = "Back up or rename the table first."

    def matches(self, statement):
        return isinstance(statement, exp.Drop) and statement.args.get("kind") == "TABLE"


class TruncateTable(Rule):
    message = "TRUNCATE removes every row."
    suggestion = "Back up first, or use DELETE with a WHERE clause."

    def matches(self, statement):
        return isinstance(statement, exp.TruncateTable)


class DeleteWithoutWhere(Rule):
    message = "DELETE has no WHERE clause."
    suggestion = "Add a WHERE condition."

    def matches(self, statement):
        return isinstance(statement, exp.Delete) and not statement.args.get("where")


class UpdateWithoutWhere(Rule):
    message = "UPDATE has no WHERE clause."
    suggestion = "Add a WHERE condition."

    def matches(self, statement):
        return isinstance(statement, exp.Update) and not statement.args.get("where")


RULES = [DropTable(), TruncateTable(), DeleteWithoutWhere(), UpdateWithoutWhere()]