import json
import os

from snowflake.core.table import PrimaryKey, TableColumn

from snowflake_session import create_root


def main() -> None:
    try:
        root, session, mode = create_root()
    except RuntimeError as exc:
        print(exc)
        raise SystemExit(1) from None

    database_name = os.getenv("SF_TARGET_DATABASE") or os.getenv("SF_DATABASE")
    schema_name = os.getenv("SF_TARGET_SCHEMA") or os.getenv("SF_SCHEMA")
    table_name = os.getenv("SF_TARGET_TABLE", "PYTHON_API_TABLE")

    try:
        table = root.databases[database_name].schemas[schema_name].tables[table_name]
        table_details = table.fetch()

        existing_columns = {column.name.upper() for column in table_details.columns or []}
        if "ELEVATION" not in existing_columns:
            table_details.columns.append(
                TableColumn(
                    name="ELEVATION",
                    datatype="int",
                    nullable=False,
                    constraints=[PrimaryKey()],
                )
            )
            table.create_or_alter(table_details)

        updated_table = table.fetch()

        print(f"Connected to Snowflake using {mode}.")
        print(f"Table altered: {database_name}.{schema_name}.{table_name}")
        print(json.dumps(updated_table.to_dict(), indent=2, default=str))
    except Exception as exc:
        print(f"Failed to alter table: {exc}")
        raise SystemExit(1) from None
    finally:
        session.close()


if __name__ == "__main__":
    main()
