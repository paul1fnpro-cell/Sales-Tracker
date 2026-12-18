import os
import subprocess
from datetime import datetime

from db.database import db_config


def create_backup(folder):
    """Создаёт резервную копию БД через pg_dump и возвращает путь к файлу"""
    file_name = f"sales_tracker_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.sql"
    path = os.path.join(folder, file_name)

    # пароль передаём через переменную окружения, чтобы pg_dump не спрашивал его
    environment = os.environ.copy()
    environment["PGPASSWORD"] = db_config["password"] or ""

    command = [
        "pg_dump",
        "-h", db_config["host"] or "localhost",
        "-U", db_config["user"],
        "-d", db_config["database"],
        "-f", path,
    ]

    try:
        result = subprocess.run(command, env=environment, capture_output=True, text=True)
    except FileNotFoundError:
        raise RuntimeError("Программа pg_dump не найдена. Проверьте, что она доступна в терминале.")

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "pg_dump завершился с ошибкой")

    return path