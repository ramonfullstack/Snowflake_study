from snowflake_session import create_root


def main() -> None:
    try:
        root, session, mode = create_root()
    except RuntimeError as exc:
        print(exc)
        raise SystemExit(1) from None

    try:
        _ = root
        version_row = session.sql("select current_version() as version").collect()[0]
        print(f"Connected to Snowflake using {mode}.")
        print(f"Snowflake version: {version_row[0]}")
    except Exception as exc:
        print(f"Connection failed: {exc}")
        raise SystemExit(1) from None
    finally:
        session.close()


if __name__ == "__main__":
    main()
