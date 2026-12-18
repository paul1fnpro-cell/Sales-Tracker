from datetime import datetime

from db import database
from utils.logger import get_logger
from utils.session import get_username
from utils.validators import calculate_total, is_valid_role

logger = get_logger("functions")

def log_action(action, details=""):
    """Записывает действие пользователя в таблицу audit_log и в файл app.log"""
    username = get_username() or "system"
    created_at = datetime.now().strftime("%d.%m.%Y %H:%M:%S")

    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute(
        "insert into audit_log (username, action, details, created_at) values (%s, %s, %s, %s)",
        (username, action, details[:300], created_at)
    )

    connection.commit()
    cursor.close()
    connection.close()
    logger.info("[%s] %s: %s", username, action, details)


def get_audit_log(limit=200):
    """Возвращает последние записи журнала: дата, пользователь, действие, подробности"""
    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute(
        "select created_at, username, action, details from audit_log order by id desc limit %s",
        (limit,)
    )
    records = cursor.fetchall()

    cursor.close()
    connection.close()
    return records

def get_all_products():
    """Возвращает список всех товаров"""
    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute("select * from products order by id")
    products = cursor.fetchall()

    cursor.close()
    connection.close()
    return products


def add_product(name, price, stock):
    """Добавляет новый товар"""
    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute(
        "insert into products (name, price, stock) values (%s, %s, %s)",
        (name, price, stock)
    )

    connection.commit()
    cursor.close()
    connection.close()
    log_action("Добавление товара", f"'{name}', цена {price}, остаток {stock}")


def update_product(product_id, name, price, stock):
    """Обновляет данные товара по id"""
    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute(
        "update products set name = %s, price = %s, stock = %s where id = %s",
        (name, price, stock, product_id)
    )

    connection.commit()
    cursor.close()
    connection.close()
    log_action("Изменение товара", f"id {product_id}: '{name}', цена {price}, остаток {stock}")


def delete_product(product_id):
    """Удаляет товар по id. Если у товара есть продажи, откатывает изменения и пробрасывает ошибку"""
    connection = database.connect()
    cursor = connection.cursor()

    try:
        cursor.execute("select name from products where id = %s", (product_id,))
        row = cursor.fetchone()

        cursor.execute("delete from products where id = %s", (product_id,))
        connection.commit()
    except Exception as error:
        connection.rollback()
        logger.error("не удалось удалить товар %s: %s", product_id, error)
        raise
    finally:
        cursor.close()
        connection.close()

    name = row[0] if row else product_id
    log_action("Удаление товара", f"'{name}' (id {product_id})")



def add_sale(product_id, user_id, quantity, sale_date):
    """Записывает продажу и уменьшает остаток товара одной транзакцией"""
    connection = database.connect()
    cursor = connection.cursor()

    try:
        cursor.execute("select name, price from products where id = %s", (product_id,))
        product_name, price = cursor.fetchone()
        total_price = calculate_total(price, quantity)

        cursor.execute(
            "insert into sales (product_id, user_id, quantity, total_price, sale_date) values (%s, %s, %s, %s, %s)",
            (product_id, user_id, quantity, total_price, sale_date)
        )
        cursor.execute(
            "update products set stock = stock - %s where id = %s",
            (quantity, product_id)
        )
        connection.commit()
    except Exception as error:
        connection.rollback()
        logger.error("не удалось записать продажу: %s", error)
        raise
    finally:
        cursor.close()
        connection.close()

    log_action("Новая продажа", f"{product_name} x{quantity} на сумму {total_price}")


def get_all_sales():
    """Возвращает все продажи: id, продавец, товар, количество, сумма, дата"""
    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute("""
        select sales.id, users.username, products.name, sales.quantity, sales.total_price, sales.sale_date
        from sales
        join users on sales.user_id = users.id
        join products on sales.product_id = products.id
        order by sales.id
    """)
    sales = cursor.fetchall()

    cursor.close()
    connection.close()
    return sales


def get_user_sales(user_id):
    """Возвращает продажи одного продавца в том же формате, что и get_all_sales"""
    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute("""
        select sales.id, users.username, products.name, sales.quantity, sales.total_price, sales.sale_date
        from sales
        join users on sales.user_id = users.id
        join products on sales.product_id = products.id
        where sales.user_id = %s
        order by sales.id
    """, (user_id,))
    sales = cursor.fetchall()

    cursor.close()
    connection.close()
    return sales


def delete_sale(sale_id):
    """Удаляет продажу и возвращает товар на склад. При ошибке откатывает все изменения"""
    connection = database.connect()
    cursor = connection.cursor()
    details = None

    try:
        cursor.execute("""
            select sales.product_id, sales.quantity, products.name, users.username, sales.total_price
            from sales
            join products on sales.product_id = products.id
            join users on sales.user_id = users.id
            where sales.id = %s
        """, (sale_id,))
        sale = cursor.fetchone()

        if sale:
            product_id, quantity, product_name, seller, total_price = sale

            cursor.execute(
                "update products set stock = stock + %s where id = %s",
                (quantity, product_id)
            )
            cursor.execute("delete from sales where id = %s", (sale_id,))
            connection.commit()
            details = f"продажа {sale_id}: {product_name} x{quantity} на {total_price}, продавец {seller}"

    except Exception as error:
        connection.rollback()
        logger.error("не удалось удалить продажу %s: %s", sale_id, error)
    finally:
        cursor.close()
        connection.close()

    if details:
        log_action("Удаление продажи", details)

def get_all_users():
    """Возвращает всех пользователей: id, username, password, role"""
    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute("select * from users order by id")
    users = cursor.fetchall()

    cursor.close()
    connection.close()
    return users


def add_user(username, password, role):
    """Добавляет нового пользователя с ролью admin или user"""
    if not is_valid_role(role):
        raise ValueError("Недопустимая роль")

    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute(
        "insert into users (username, password, role) values (%s, %s, %s)",
        (username, password, role)
    )

    connection.commit()
    cursor.close()
    connection.close()
    log_action("Создание пользователя", f"{username}, роль {role}")


def delete_user(user_id):
    """Удаляет пользователя. Если у него есть продажи, откатывает изменения и пробрасывает ошибку"""
    connection = database.connect()
    cursor = connection.cursor()

    try:
        cursor.execute("select username from users where id = %s", (user_id,))
        row = cursor.fetchone()

        cursor.execute("delete from users where id = %s", (user_id,))
        connection.commit()
    except Exception as error:
        connection.rollback()
        logger.error("не удалось удалить пользователя %s: %s", user_id, error)
        raise
    finally:
        cursor.close()
        connection.close()

    name = row[0] if row else user_id
    log_action("Удаление пользователя", f"{name} (id {user_id})")


def update_user_role(user_id, new_role):
    """Меняет роль пользователя на admin или user"""
    if not is_valid_role(new_role):
        raise ValueError("Недопустимая роль")

    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute("select username from users where id = %s", (user_id,))
    row = cursor.fetchone()
    cursor.execute("update users set role = %s where id = %s", (new_role, user_id))

    connection.commit()
    cursor.close()
    connection.close()
    log_action("Смена роли", f"{row[0] if row else user_id} -> {new_role}")

def get_top_products():
    """Возвращает товары, отсортированные по количеству проданных штук"""
    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute("""
        select products.name, sum(sales.quantity) as total_sold
        from sales
        join products on sales.product_id = products.id
        group by products.name
        order by total_sold desc
    """)
    top_products = cursor.fetchall()

    cursor.close()
    connection.close()
    return top_products


def get_total_revenue():
    """Возвращает общую сумму всех продаж"""
    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute("select sum(total_price) from sales")
    total_revenue = cursor.fetchone()[0]

    cursor.close()
    connection.close()
    return total_revenue


def get_sales_by_date(date_from, date_to):
    """Возвращает продажи за период между двумя датами"""
    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute("""
        select sales.id, users.username, products.name, sales.quantity, sales.total_price, sales.sale_date
        from sales
        join users on sales.user_id = users.id
        join products on sales.product_id = products.id
        where sales.sale_date between %s and %s
    """, (date_from, date_to))
    sales = cursor.fetchall()

    cursor.close()
    connection.close()
    return sales