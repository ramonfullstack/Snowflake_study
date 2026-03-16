import os

from snowflake.core import CreateMode
from snowflake.core.database import Database
from snowflake.core.schema import Schema
from snowflake.core.table import Table, TableColumn

from snowflake_session import create_root


def main() -> None:
    try:
        root, session, mode = create_root()
    except RuntimeError as exc:
        print(exc)
        raise SystemExit(1) from None

    database_name = os.getenv("SF_TARGET_DATABASE") or os.getenv("SF_DATABASE")
    schema_name = os.getenv("SF_TARGET_SCHEMA") or os.getenv("SF_SCHEMA")

    try:
        root.databases.create(
            Database(name=database_name),
            mode=CreateMode.if_not_exists,
        )

        schema = root.databases[database_name].schemas[schema_name]
        root.databases[database_name].schemas.create(
            Schema(name=schema_name),
            mode=CreateMode.if_not_exists,
        )

        table = schema.tables.create(
            Table(
                name="PYTHON_API_TABLE",
                columns=[
                    TableColumn(
                        name="TEMPERATURE",
                        datatype="int",
                        nullable=False,
                    ),
                    TableColumn(
                        name="LOCATION",
                        datatype="string",
                    ),
                ],
            ),
            mode=CreateMode.or_replace,
        )

        print(f"Connected to Snowflake using {mode}.")
        print(f"Database ensured: {database_name}")
        print(f"Schema ensured: {database_name}.{schema_name}")
        print(f"Table created or replaced: {database_name}.{schema_name}.{table.name}")
    except Exception as exc:
        print(f"Failed to create table: {exc}")
        raise SystemExit(1) from None
    finally:
        session.close()


if __name__ == "__main__":
    main()
