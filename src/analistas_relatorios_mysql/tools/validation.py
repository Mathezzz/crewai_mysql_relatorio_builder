from __future__ import annotations

import re

DEFAULT_LIMIT = 100
MAX_LIMIT = 1000

_FORBIDDEN_SQL = re.compile(
    r"\b(insert|update|delete|replace|merge|upsert|create|alter|drop|truncate|"
    r"grant|revoke|commit|rollback|start|begin|set|lock|unlock|call|do|load|"
    r"analyze|optimize|repair)\b",
    re.IGNORECASE,
)

_ALLOWED_START = re.compile(r"^(select|show|describe|desc|explain|with)\b", re.IGNORECASE)


def normalize_and_validate_sql(sql: str) -> str:
    statement = (sql or "").strip()
    if not statement:
        raise ValueError("A query SQL está vazia.")

    if re.search(r"(--|/\*|\*/|#)", statement):
        raise ValueError("Comentários SQL não são permitidos.")

    if statement.endswith(";"):
        statement = statement[:-1].strip()

    if ";" in statement:
        raise ValueError("Apenas uma instrução SQL é permitida por execução.")

    if not _ALLOWED_START.match(statement):
        raise ValueError("A query deve iniciar com SELECT, SHOW, DESCRIBE, EXPLAIN ou WITH.")

    if _FORBIDDEN_SQL.search(statement):
        raise ValueError("A query contém comandos não permitidos para modo somente leitura.")

    if statement.lower().startswith("with") and not re.search(r"\bselect\b", statement, re.IGNORECASE):
        raise ValueError("CTE sem SELECT final não é permitida.")

    return statement


def clamp_limit(limit: int | None) -> int:
    if limit is None:
        return DEFAULT_LIMIT
    if limit < 1:
        return 1
    if limit > MAX_LIMIT:
        return MAX_LIMIT
    return limit


def apply_limit_policy(sql: str) -> str:
    normalized = sql.strip()
    is_select_like = bool(re.match(r"^(select|with)\b", normalized, re.IGNORECASE))
    if not is_select_like:
        return normalized

    has_limit = bool(re.search(r"\blimit\b", normalized, re.IGNORECASE))
    limit_to_apply = MAX_LIMIT if has_limit else DEFAULT_LIMIT
    return f"SELECT * FROM ({normalized}) AS __safe_query LIMIT {limit_to_apply}"


def validate_identifier(identifier: str, kind: str = "identificador") -> str:
    name = (identifier or "").strip()
    if not name:
        raise ValueError(f"{kind.capitalize()} está vazio.")

    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_$]*(\.[A-Za-z_][A-Za-z0-9_$]*)*", name):
        raise ValueError(f"{kind.capitalize()} inválido: use apenas letras, números e underscore.")
    return name


def quote_identifier(identifier: str) -> str:
    parts = identifier.split(".")
    quoted = [f"`{part}`" for part in parts]
    return ".".join(quoted)
