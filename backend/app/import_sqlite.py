"""Copy records from a previous MCEDT SQLite installation into PostgreSQL."""
import argparse
import asyncio
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import DateTime, Integer, select, text

from app.core.database import engine, init_db
from app.models.simulation import AllocationModel, KPISnapshotModel, ScenarioModel, SimulationRunModel

TABLES = [model.__table__ for model in
          (SimulationRunModel, KPISnapshotModel, ScenarioModel, AllocationModel)]


def read_rows(source, table):
    columns = ", ".join(column.name for column in table.columns)
    rows = [dict(row) for row in source.execute(f"SELECT {columns} FROM {table.name}")]
    for row in rows:
        for column in table.columns:
            value = row[column.name]
            if value is not None and isinstance(column.type, DateTime):
                timestamp = datetime.fromisoformat(value)
                row[column.name] = timestamp if timestamp.tzinfo else timestamp.replace(tzinfo=timezone.utc)
    return rows


async def migrate(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as source:
        source.row_factory = sqlite3.Row
        source.execute("BEGIN")
        existing = {row[0] for row in source.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        tables = [table for table in TABLES if table.name in existing]
        if not tables:
            raise ValueError("No se encontraron tablas de MCEDT en el archivo SQLite.")
        data = [(table, read_rows(source, table)) for table in tables]

    try:
        await init_db()
        async with engine.begin() as conn:
            names = ", ".join(table.name for table in TABLES)
            await conn.execute(text(f"LOCK TABLE {names} IN ACCESS EXCLUSIVE MODE"))
            for table, rows in data:
                if not rows:
                    continue
                if await conn.scalar(select(table.c.id).limit(1)) is not None:
                    raise ValueError(f"La tabla PostgreSQL {table.name} debe estar vacía.")
                await conn.execute(table.insert(), rows)
                if isinstance(table.c.id.type, Integer):
                    await conn.execute(text(
                        "SELECT setval(pg_get_serial_sequence(:table_name, 'id'), :last_id)"
                    ), {"table_name": table.name, "last_id": max(1, max(row["id"] for row in rows))})
    finally:
        await engine.dispose()

    for table, rows in data:
        print(f"{table.name}: {len(rows)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sqlite", type=Path)
    args = parser.parse_args()
    try:
        asyncio.run(migrate(args.sqlite.resolve(strict=True)))
    except (ValueError, OSError, sqlite3.Error) as exc:
        parser.exit(1, f"{exc}\n")
