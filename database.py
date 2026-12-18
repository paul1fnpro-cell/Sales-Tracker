import os
import psycopg2
from dotenv import load_dotenv

from utils.logger import get_logger

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

logger = get_logger("database")

db_config = {
    "host": os.getenv("DB_HOST"),
    "database": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD")
}


def connect():
    """Открывает соединение с PostgreSQL. При ошибке пишет её в лог и возвращает None"""
    try:
        return psycopg2.connect(**db_config)
    except Exception as error:
        logger.error("ошибка подключения к БД: %s", error)
        print(f"ошибка подключения: {error}")
        return None


def create_tables():
    """Создаёт таблицы, если их ещё нет"""
    connection = connect()
    cursor = connection.cursor()

    cursor.execute("""
        create table if not exists users (
            id serial primary key,
            username varchar(100) not null,
            password varchar(100) not null,
            role varchar(20) not null
        )
    """)

    cursor.execute("""
        create table if not exists products (
            id serial primary key,
            name varchar(200) not null,
            price numeric(10, 2) not null,
            stock integer
        )
    """)

    cursor.execute("""
        create table if not exists sales (
            id serial primary key,
            product_id integer,
            user_id integer,
            quantity integer,
            total_price numeric(10, 2),
            sale_date varchar(50),
            foreign key (product_id) references products(id),
            foreign key (user_id) references users(id)
        )
    """)

    cursor.execute("""
        create table if not exists audit_log (
            id serial primary key,
            username varchar(100),
            action varchar(100),
            details varchar(300),
            created_at varchar(50)
        )
    """)

    connection.commit()
    cursor.close()
    connection.close()
    logger.info("таблицы проверены")


def create_admin():
    """Создаёт пользователя admin, если его ещё нет"""
    connection = connect()
    cursor = connection.cursor()

    cursor.execute("select * from users where username = 'admin'")
    admin = cursor.fetchone()

    if not admin:
        cursor.execute(
            "insert into users (username, password, role) values ('admin', 'admin123', 'admin')"
        )
        connection.commit()
        logger.info("создан пользователь admin")

    cursor.close()
    connection.close()


def init_db():
    """Готовит базу к работе. Вызывается один раз при запуске приложения"""
    create_tables()
    create_admin()


def get_user(username, password):
    """Возвращает пользователя (id, username, password, role) если логин и пароль верны, иначе None"""
    connection = connect()
    cursor = connection.cursor()

    cursor.execute(
        "select * from users where username = %s and password = %s",
        (username, password)
    )
    user = cursor.fetchone()

    cursor.close()
    connection.close()
    return user