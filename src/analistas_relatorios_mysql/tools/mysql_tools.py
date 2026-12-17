from __future__ import annotations

import json

from crewai.tools import tool

from .db import run_read_query
from .validation import (
    apply_limit_policy,
    clamp_limit,
    normalize_and_validate_sql,
    quote_identifier,
    validate_identifier,
)


def _to_json(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False)


@tool("mysql_show_tables")
def mysql_show_tables() -> str:
    """Executa SHOW FULL TABLES para listar tabelas e views do banco atual."""
    try:
        result = run_read_query("SHOW FULL TABLES")
        return _to_json(result)
    except Exception as exc:
        return _to_json({"erro": f"Falha ao executar SHOW FULL TABLES: {exc}"})


@tool("mysql_describe_tabela")
def mysql_describe_tabela(tabela: str) -> str:
    """Executa DESCRIBE em uma tabela ou view para inspecionar suas colunas e tipos."""
    try:
        table_name = validate_identifier(tabela, "nome da tabela")
        quoted_table = quote_identifier(table_name)
        result = run_read_query(f"DESCRIBE {quoted_table}")
        return _to_json(result)
    except Exception as exc:
        return _to_json({"erro": f"Falha ao executar DESCRIBE: {exc}"})


@tool("mysql_listar_tabelas")
def mysql_listar_tabelas() -> str:
    """Lista as tabelas disponíveis no banco MySQL atual."""
    try:
        result = run_read_query(
            """
            SELECT table_name AS tabela
            FROM information_schema.tables
            WHERE table_schema = DATABASE()
              AND table_type = 'BASE TABLE'
            ORDER BY table_name
            """
        )
        return _to_json(result)
    except Exception as exc:
        return _to_json({"erro": f"Falha ao listar tabelas: {exc}"})


@tool("mysql_listar_colunas_tabela")
def mysql_listar_colunas_tabela(tabela: str) -> str:
    """Lista as colunas de uma tabela do banco atual."""
    try:
        table_name = validate_identifier(tabela, "nome da tabela")
        result = run_read_query(
            """
            SELECT
                column_name AS coluna,
                data_type AS tipo,
                is_nullable AS aceita_nulo,
                column_key AS chave,
                extra AS extra
            FROM information_schema.columns
            WHERE table_schema = DATABASE()
              AND table_name = :table_name
            ORDER BY ordinal_position
            """,
            {"table_name": table_name.split(".")[-1]},
        )
        return _to_json(result)
    except Exception as exc:
        return _to_json({"erro": f"Falha ao listar colunas: {exc}"})


@tool("mysql_listar_views")
def mysql_listar_views() -> str:
    """Lista as views disponíveis no banco MySQL atual."""
    try:
        result = run_read_query(
            """
            SELECT table_name AS view
            FROM information_schema.views
            WHERE table_schema = DATABASE()
            ORDER BY table_name
            """
        )
        return _to_json(result)
    except Exception as exc:
        return _to_json({"erro": f"Falha ao listar views: {exc}"})


@tool("mysql_consultar_view")
def mysql_consultar_view(view: str, limite: int = 100) -> str:
    """Consulta diretamente uma view pelo nome, com limite de linhas."""
    try:
        view_name = validate_identifier(view, "nome da view")
        safe_limit = clamp_limit(limite)
        quoted_view = quote_identifier(view_name)
        query = f"SELECT * FROM {quoted_view} LIMIT {safe_limit}"
        result = run_read_query(query)
        return _to_json(result)
    except Exception as exc:
        return _to_json({"erro": f"Falha ao consultar view: {exc}"})


@tool("mysql_query_sql_validada")
def mysql_query_sql_validada(sql: str) -> str:
    """Executa query SQL em modo somente leitura, validando segurança e sintaxe básica."""
    try:
        validated = normalize_and_validate_sql(sql)
        query_with_policy = apply_limit_policy(validated)
        result = run_read_query(query_with_policy)
        return _to_json(result)
    except Exception as exc:
        return _to_json({"erro": f"Falha ao executar query validada: {exc}"})


def get_mysql_tools() -> list:
    return [
        mysql_show_tables,
        mysql_describe_tabela,
        mysql_listar_tabelas,
        mysql_listar_colunas_tabela,
        mysql_listar_views,
        mysql_consultar_view,
        mysql_query_sql_validada,
    ]
