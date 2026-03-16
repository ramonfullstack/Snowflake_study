# Snowflake Python starter

This workspace is set up to help you start with the Snowflake Python APIs on Windows.

## Why a new virtual environment?

The existing `.venv` in this workspace uses Python 3.14, while the Snowflake Python APIs documentation currently lists support for Python 3.10 through 3.13.

Use the new environment created for this project:

```powershell
.\.venv-snowflake\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Choose one connection method

### Method 1: `.env` file inside this project

```powershell
Copy-Item .env.example .env
```

Then edit `.env` with your Snowflake values.

### Method 2: `connections.toml`

Copy the contents of `connections.toml.example` into your user file:

```text
%USERPROFILE%\.snowflake\connections.toml
```

Then set this in `.env`:

```text
SF_CONNECTION_NAME=myconnection
```

## Run the connection test

```powershell
python check_connection.py
```

If the connection works, the script prints the Snowflake version.

## Retrieve object data

The tutorial section `Retrieve object data` fits best as a separate script after the connection test is working.

Before retrieving metadata, you can create the tutorial table with:

```powershell
python create_table.py
```

This script creates or replaces `PYTHON_API_TABLE` in the configured database and schema with this structure:

```text
TEMPERATURE int not null
LOCATION string
```

To alter the existing table the same way as the tutorial, run:

```powershell
python alter_table.py
```

This script does the tutorial flow against your existing table:

```python
table_details = table.fetch()
table_details.columns.append(
	TableColumn(
		name="ELEVATION",
		datatype="int",
		nullable=False,
		constraints=[PrimaryKey()],
	)
)
table.create_or_alter(table_details)
```

After that, you can confirm the metadata with:

```powershell
python retrieve_object_data.py
```

## Create And Manage A Warehouse

To implement the warehouse section of Tutorial 1, run:

```powershell
python manage_warehouse.py
```

This script follows the tutorial flow:

```python
warehouses = root.warehouses

warehouse = warehouses.create(
	Warehouse(
		name="PYTHON_API_WH",
		warehouse_size="SMALL",
		auto_suspend=500,
	),
	mode=CreateMode.or_replace,
)

warehouse_details = warehouse.fetch()
warehouse = warehouses.create(
	Warehouse(
		name="PYTHON_API_WH",
		warehouse_size="LARGE",
		auto_suspend=500,
	),
	mode=CreateMode.or_replace,
)
```

The warehouse behavior is controlled by `.env`:

```text
SF_TARGET_WAREHOUSE=PYTHON_API_WH
SF_TARGET_WAREHOUSE_SIZE=SMALL
SF_UPDATED_WAREHOUSE_SIZE=LARGE
SF_WAREHOUSE_AUTO_SUSPEND=500
SF_SUSPEND_WAREHOUSE=false
SF_DROP_WAREHOUSE=false
```

If you set `SF_SUSPEND_WAREHOUSE=true`, the script suspends the warehouse after resizing it.
If you set `SF_DROP_WAREHOUSE=true`, the script drops the warehouse at the end.

This project now includes:

```powershell
python retrieve_object_data.py
```

It uses the Snowflake Python API pattern from the tutorial:

```python
table = root.databases[database_name].schemas[schema_name].tables[table_name]
table_details = table.fetch()
table_details.to_dict()
```

Set the target object in `.env`:

```text
SF_TARGET_DATABASE=DEMO_DB
SF_TARGET_SCHEMA=PUBLIC
SF_TARGET_TABLE=PYTHON_API_TABLE
```

If you prefer, you can also keep `SF_TARGET_DATABASE` and `SF_TARGET_SCHEMA` unset and the script will reuse `SF_DATABASE` and `SF_SCHEMA`.

## Notes

- Replace underscores with dashes in the Snowflake account identifier if needed.
- For your account, use `EMTHYJR-RJA62751` as the `account` value. Do not use only `RJA62751` and do not use the full `snowflakecomputing.com` URL.
- Keep `.env` out of source control.
- `check_connection.py` creates a Snowpark `Session` and a Snowflake `Root` object, which matches the Snowflake Python API tutorial flow.
- `create_table.py` is the adapted version of the tutorial table creation step for your project structure.
- `alter_table.py` is the adapted version of the tutorial table alteration step using `fetch()` plus `create_or_alter()`.
- `retrieve_object_data.py` is the place to implement tutorial steps based on `fetch()` for table metadata.
- `manage_warehouse.py` is the adapted version of the tutorial warehouse lifecycle step: create, fetch, list, resize, and optionally suspend or drop.