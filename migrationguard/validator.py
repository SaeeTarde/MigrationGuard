import sqlfluff

ERROR_CODES = {"PRS", "LXR", "TMP"}  # parsing, lexing, templating errors


def syntax_errors(sql):
    lines = sql.splitlines()
    errors = []
    for v in sqlfluff.lint(sql, dialect="mysql"):
        if v["code"] in ERROR_CODES:
            line = v["start_line_no"]
            text = lines[line - 1].strip() if 0 < line <= len(lines) else ""
            errors.append({
                "location": f"line {line}",
                "rule": "SyntaxError",
                "severity": "HIGH",
                "message": f"Invalid SQL near: {text}",
                "suggestion": "Check spelling, commas, brackets and reserved words.",
                "statement": text,
            })
    return errors