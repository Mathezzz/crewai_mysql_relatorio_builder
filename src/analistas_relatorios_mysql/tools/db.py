from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date, datetime, time
from decimal import Decimal
from functools import lru_cache
from typing import Any
from urllib.parse import quote_plus

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from dotenv import load_dotenv

load_dotenv(override=False)


@dataclass(frozen=True)
class MysqlConfig:
    host: str
    port: int
    user: str
    password: str
    database: str
    charset: str = "utf8mb4"
    connect_timeout: int = 10
    query_timeout_ms: int = 30000

    @classmethod
    def from_env(cls) -> "MysqlConfig":
        missing = [
            name
            for name in ["MYSQL_HOST", "MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE"]
            if not os.getenv(name)
        ]
        if missing:
            raise ValueError(
                "Variáveis de ambiente MySQL ausentes: " + ", ".join(missing)
            )

        return cls(
            host=os.getenv("MYSQL_HOST", ""),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", ""),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database=os.getenv("MYSQL_DATABASE", ""),
            charset=os.getenv("MYSQL_CHARSET", "utf8mb4"),
            connect_timeout=int(os.getenv("MYSQL_CONNECT_TIMEOUT", "10")),
            query_timeout_ms=int(os.getenv("MYSQL_QUERY_TIMEOUT_MS", "30000")),
        )

    def sqlalchemy_url(self) -> str:
        user = quote_plus(self.user)
        password = quote_plus(self.password)
        host = self.host
        database = quote_plus(self.database)
        return (
            f"mysql+pymysql://{user}:{password}@{host}:{self.port}/{database}"
            f"?charset={self.charset}"
        )


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    cfg = MysqlConfig.from_env()
    return create_engine(
        cfg.sqlalchemy_url(),
        pool_pre_ping=True,
        pool_recycle=1800,
        connect_args={"connect_timeout": cfg.connect_timeout},
    )


def _serialize_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    return value


def run_read_query(query: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    cfg = MysqlConfig.from_env()
    engine = get_engine()
    with engine.connect() as conn:
        try:
            conn.execute(
                text("SET SESSION MAX_EXECUTION_TIME = :timeout_ms"),
                {"timeout_ms": cfg.query_timeout_ms},
            )
        except Exception:
            pass

        result = conn.execute(text(query), params or {})
        rows = result.fetchall()
        columns = list(result.keys())

    serialized_rows = [
        [_serialize_value(value) for value in row]
        for row in rows
    ]

    return {
        "colunas": columns,
        "linhas": serialized_rows,
        "total_linhas": len(serialized_rows),
    }
