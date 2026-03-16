import json
import os

from snowflake.core import CreateMode
from snowflake.core.warehouse import Warehouse

from snowflake_session import create_root


def as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def main() -> None:
    try:
        root, session, mode = create_root()
    except RuntimeError as exc:
        print(exc)
        raise SystemExit(1) from None

    warehouse_name = os.getenv("SF_TARGET_WAREHOUSE", "PYTHON_API_WH")
    initial_size = os.getenv("SF_TARGET_WAREHOUSE_SIZE", "SMALL")
    updated_size = os.getenv("SF_UPDATED_WAREHOUSE_SIZE", "LARGE")
    auto_suspend = int(os.getenv("SF_WAREHOUSE_AUTO_SUSPEND", "500"))
    suspend_after_update = as_bool(os.getenv("SF_SUSPEND_WAREHOUSE"), default=False)
    drop_after_update = as_bool(os.getenv("SF_DROP_WAREHOUSE"), default=False)

    try:
        warehouses = root.warehouses

        warehouse = warehouses.create(
            Warehouse(
                name=warehouse_name,
                warehouse_size=initial_size,
                auto_suspend=auto_suspend,
            ),
            mode=CreateMode.or_replace,
        )

        created_details = warehouse.fetch()
        matching_warehouses = [item.to_dict() for item in warehouses.iter(like=warehouse_name)]

        warehouse = warehouses.create(
            Warehouse(
                name=warehouse_name,
                warehouse_size=updated_size,
                auto_suspend=auto_suspend,
            ),
            mode=CreateMode.or_replace,
        )

        updated_details = warehouse.fetch()

        print(f"Connected to Snowflake using {mode}.")
        print(f"Warehouse created or replaced: {warehouse_name}")
        print("Initial warehouse details:")
        print(json.dumps(created_details.to_dict(), indent=2, default=str))
        print("Matching warehouses:")
        print(json.dumps(matching_warehouses, indent=2, default=str))
        print(f"Warehouse resized to: {updated_size}")
        print(json.dumps(updated_details.to_dict(), indent=2, default=str))

        if suspend_after_update:
            warehouse.suspend()
            print(f"Warehouse suspended: {warehouse_name}")

        if drop_after_update:
            warehouse.drop()
            print(f"Warehouse dropped: {warehouse_name}")
    except Exception as exc:
        print(f"Failed to manage warehouse: {exc}")
        raise SystemExit(1) from None
    finally:
        session.close()


if __name__ == "__main__":
    main()
