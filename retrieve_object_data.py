import json
import os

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
        print(f"Connected to Snowflake using {mode}.")
        print(f"Retrieving metadata for {database_name}.{schema_name}.{table_name}")
        print(json.dumps(table_details.to_dict(), indent=2, default=str))
    except Exception as exc:
        print(f"Failed to retrieve object data: {exc}")
        raise SystemExit(1) from None
    finally:
        session.close()


if __name__ == "__main__":
    main()
