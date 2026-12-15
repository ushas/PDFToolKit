import json
from pathlib import Path
import mysql.connector
from mysql.connector import Error, errorcode

def _load_db_config(config_path: str = "config.json") -> tuple[bool, str, dict | None]:
    cfg_file = Path(config_path)
    if not cfg_file.exists():
        return False, f"Error: Configuration file '{config_path}' is not available.", None

    try:
        data = json.loads(cfg_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return False, f"Error: Invalid JSON in '{config_path}' ({e.msg}).", None

    mysql_cfg = data.get("mysql")
    if not isinstance(mysql_cfg, dict):
        return False, f"Error: 'mysql' settings were not found in '{config_path}'.", None

    for key in ["host", "user", "password", "database", "table"]:
        if key not in mysql_cfg or not str(mysql_cfg[key]).strip():
            return False, f"Error: Missing MySQL setting '{key}' in '{config_path}'.", None

    return True, "OK", mysql_cfg

def save_questions_to_mysql(records: list[dict], config_path: str = "config.json") -> tuple[bool, str]:
    if not records:
        return False, "Warning: No extracted questions available to store in MySQL."

    ok, msg, db_cfg = _load_db_config(config_path)
    if not ok or db_cfg is None:
        return False, msg

    conn = None
    cursor = None
    db_name = db_cfg["database"]
    table_name = db_cfg["table"]

    try:
        conn = mysql.connector.connect(
            host=db_cfg["host"],
            port=int(db_cfg.get("port", 3306)),
            user=db_cfg["user"],
            password=db_cfg["password"],
            database=db_name,
            connection_timeout=5
        )
        cursor = conn.cursor()

        cursor.execute("SHOW TABLES LIKE %s", (table_name,))
        if cursor.fetchone() is None:
            return False, f"Error: Table '{table_name}' is not available in database '{db_name}'."

        insert_sql = f"""
            INSERT INTO `{table_name}`
            (subject_name, chapter_name, question_text, answer_options, correct_answer, source_pdf)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        rows_to_insert = [
            (
                r["subject_name"],
                r["chapter_name"],
                r["question_text"],
                r["answer_options"],
                r["correct_answer"],
                r["source_pdf"]
            )
            for r in records
        ]

        cursor.executemany(insert_sql, rows_to_insert)
        conn.commit()
        return True, f"Saved {cursor.rowcount} question(s) to MySQL ({db_name}.{table_name})."

    except Error as err:
        if conn:
            conn.rollback()
        if err.errno == errorcode.ER_BAD_DB_ERROR:
            return False, f"Error: Database '{db_name}' is not available on MySQL server."
        if err.errno == errorcode.ER_NO_SUCH_TABLE:
            return False, f"Error: Table '{table_name}' is not available in '{db_name}'."
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            return False, "Error: MySQL access denied (check username/password in config.json)."
        if err.errno in (errorcode.CR_CONN_HOST_ERROR, errorcode.CR_CONNECTION_ERROR):
            return False, "Error: MySQL server is not available (check if MySQL service is running)."
        return False, f"MySQL Database Error ({err.errno}): {err.msg}"

    except Exception as e:
        if conn:
            conn.rollback()
        return False, f"Unexpected DB Error: {e}"

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def fetch_questions_by_chapter(
        chapter_name: str,
        config_path: str = "config.json"
) -> tuple[bool, str, list[dict]]:
    """
    Fetches all questions matching 'chapter_name' from MySQL.
    Handles:
      1. Empty or whitespace-only chapter name input
      2. Missing database, missing table, or unreachable MySQL server
      3. No questions found for the given chapter name
    """
    # Error Handling 1: Empty string provided as input
    if not chapter_name or not chapter_name.strip():
        return False, "Error: Chapter name cannot be empty. Please provide a valid chapter name (e.g., --chapter \"Chapter 1\").", []

    clean_chapter = chapter_name.strip()

    ok, msg, db_cfg = _load_db_config(config_path)
    if not ok or db_cfg is None:
        return False, msg, []

    conn = None
    cursor = None
    db_name = db_cfg["database"]
    table_name = db_cfg["table"]

    try:
        conn = mysql.connector.connect(
            host=db_cfg["host"],
            port=int(db_cfg.get("port", 3306)),
            user=db_cfg["user"],
            password=db_cfg["password"],
            database=db_name,
            connection_timeout=5
        )
        cursor = conn.cursor(dictionary=True)

        # Verify table exists before querying
        cursor.execute("SHOW TABLES LIKE %s", (table_name,))
        if cursor.fetchone() is None:
            return False, f"Error: Table '{table_name}' is not available in database '{db_name}'.", []

        query_sql = f"""
            SELECT id, subject_name, chapter_name, question_text, answer_options, correct_answer, source_pdf
            FROM `{table_name}`
            WHERE LOWER(TRIM(chapter_name)) = LOWER(%s)
            ORDER BY id ASC
        """
        cursor.execute(query_sql, (clean_chapter,))
        rows = cursor.fetchall()

        # Error Handling 2: No questions corresponding to the provided chapter name
        if not rows:
            return False, f"No questions found in database '{db_name}' for chapter '{clean_chapter}'.", []

        return True, f"Found {len(rows)} question(s) for '{clean_chapter}'.", rows

    except Error as err:
        if err.errno == errorcode.ER_BAD_DB_ERROR:
            return False, f"Error: Database '{db_name}' is not available on MySQL server.", []
        if err.errno == errorcode.ER_NO_SUCH_TABLE:
            return False, f"Error: Table '{table_name}' is not available in '{db_name}'.", []
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            return False, "Error: MySQL access denied (check username/password in config.json).", []
        if err.errno in (errorcode.CR_CONN_HOST_ERROR, errorcode.CR_CONNECTION_ERROR):
            return False, "Error: MySQL server is not available (check if MySQL service is running).", []
        return False, f"MySQL Database Error ({err.errno}): {err.msg}", []

    except Exception as e:
        return False, f"Unexpected DB Error: {e}", []

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
