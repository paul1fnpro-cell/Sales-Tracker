import psycopg2
from dotenv import load_dotenv
import os

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

db_config = {
    "host": os.getenv("DB_HOST"),
    "database": os.getenv("DB_NAME"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD")
}

def connect():
    try:
        conn = psycopg2.connect(**db_config)
        return conn
    except Exception as e:
        print(f"ошибка подключения: {e}")
        return None

def create_tables():
    conn = connect()
    cursor = conn.cursor()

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

    conn.commit()
    cursor.close()
    conn.close()
    print("таблицы созданы")

def create_admin():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("select * from users where username = 'admin'")
    admin = cursor.fetchone()

    if not admin:
        cursor.execute("""
            insert into users (username, password, role)
            values ('admin', 'admin123', 'admin')
        """)
        conn.commit()
        print("admin создан")
    else:
        print("admin уже существует")

    cursor.close()
    conn.close()

def get_user(username, password):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "select * from users where username = %s and password = %s",
        (username, password)
    )
    user = cursor.fetchone()

    cursor.close()
    conn.close()
    return user

create_tables()
create_admin()