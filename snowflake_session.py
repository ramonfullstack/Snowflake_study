import os
from pathlib import Path

from dotenv import load_dotenv
from snowflake.core import Root
from snowflake.snowpark import Session


PROJECT_ROOT = Path(__file__).resolve().parent


def load_project_env() -> None:
    load_dotenv(PROJECT_ROOT / ".env")


def build_connection_parameters() -> dict[str, str]:
    required_keys = [
        "SF_ACCOUNT",
        "SF_USER",
        "SF_PASSWORD",
        "SF_ROLE",
        "SF_WAREHOUSE",
        "SF_DATABASE",
        "SF_SCHEMA",
    ]
    missing_keys = [key for key in required_keys if not os.getenv(key)]
    if missing_keys:
        missing = ", ".join(missing_keys)
        raise RuntimeError(
            "Missing required environment variables: "
            f"{missing}. Copy .env.example to .env and fill in the values."
        )

    return {
        "account": os.environ["SF_ACCOUNT"],
        "user": os.environ["SF_USER"],
        "password": os.environ["SF_PASSWORD"],
        "role": os.environ["SF_ROLE"],
        "warehouse": os.environ["SF_WAREHOUSE"],
        "database": os.environ["SF_DATABASE"],
        "schema": os.environ["SF_SCHEMA"],
    }


def create_session() -> tuple[Session, str]:
    connection_name = os.getenv("SF_CONNECTION_NAME")
    if connection_name:
        session = Session.builder.config("connection_name", connection_name).create()
        return session, f"connection_name={connection_name}"

    session = Session.builder.configs(build_connection_parameters()).create()
    return session, "environment variables"


def create_root() -> tuple[Root, Session, str]:
    load_project_env()
    session, mode = create_session()
    return Root(session), session, mode
