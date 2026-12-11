from db import database

def get_all_products():
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute("select * from products")
    products = cursor.fetchall()

    cursor.close()
    conn.close()
    return products


def add_product(name, price, stock):
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute(
        "insert into products (name, price, stock) values (%s, %s, %s)",
        (name, price, stock)
    )

    conn.commit()
    cursor.close()
    conn.close()
    print(f"товар {name} добавлен")



def update_product(product_id, name, price, stock):
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute(
        "update products set name = %s, price = %s, stock = %s where id = %s",
        (name, price, stock, product_id)
    )

    conn.commit()
    cursor.close()
    conn.close()
    print(f"товар {product_id} обновлён")


def delete_product(product_id):
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute("delete from products where id = %s", (product_id,))

    conn.commit()
    cursor.close()
    conn.close()
    print(f"товар {product_id} удалён")

def add_sale(product_id, user_id, quantity, sale_date):
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute("select price from products where id = %s", (product_id,))
    product = cursor.fetchone()
    total_price = product[0] * quantity

    cursor.execute(
        "insert into sales (product_id, user_id, quantity, total_price, sale_date) values (%s, %s, %s, %s, %s)",
        (product_id, user_id, quantity, total_price, sale_date)
    )

    cursor.execute(
        "update products set stock = stock - %s where id = %s",
        (quantity, product_id)
    )

    conn.commit()
    cursor.close()
    conn.close()
    print(f"продажа записана, итого: {total_price}")


def get_all_sales():
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute("""
        select sales.id, users.username, products.name, sales.quantity, sales.total_price, sales.sale_date
        from sales
        join users on sales.user_id = users.id
        join products on sales.product_id = products.id
    """)
    sales = cursor.fetchall()

    cursor.close()
    conn.close()
    return sales


def get_user_sales(user_id):
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute("""
        select sales.id, products.name, sales.quantity, sales.total_price, sales.sale_date
        from sales
        join products on sales.product_id = products.id
        where sales.user_id = %s
    """, (user_id,))
    sales = cursor.fetchall()

    cursor.close()
    conn.close()
    return sales

def get_all_users():
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute("select * from users")
    users = cursor.fetchall()

    cursor.close()
    conn.close()
    return users


def add_user(username, password, role):
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute(
        "insert into users (username, password, role) values (%s, %s, %s)",
        (username, password, role)
    )

    conn.commit()
    cursor.close()
    conn.close()
    print(f"пользователь {username} добавлен")


def delete_user(user_id):
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute("delete from users where id = %s", (user_id,))

    conn.commit()
    cursor.close()
    conn.close()
    print(f"пользователь {user_id} удалён")

def get_top_products():
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute("""
        select products.name, sum(sales.quantity) as total_sold
        from sales
        join products on sales.product_id = products.id
        group by products.name
        order by total_sold desc
    """)
    top = cursor.fetchall()

    cursor.close()
    conn.close()
    return top


def get_total_revenue():
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute("select sum(total_price) from sales")
    revenue = cursor.fetchone()[0]

    cursor.close()
    conn.close()
    return revenue


def get_sales_by_date(date_from, date_to):
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute("""
        select sales.id, users.username, products.name, sales.quantity, sales.total_price, sales.sale_date
        from sales
        join users on sales.user_id = users.id
        join products on sales.product_id = products.id
        where sales.sale_date between %s and %s
    """, (date_from, date_to))
    sales = cursor.fetchall()

    cursor.close()
    conn.close()
    return sales

def delete_sale(sale_id):
    conn = database.connect()
    cursor = conn.cursor()

    try:
       
        cursor.execute("select product_id, quantity from sales where id = %s", (sale_id,))
        sale = cursor.fetchone()

        if sale:
            
            cursor.execute(
                "update products set stock = stock + %s where id = %s",
                (sale[1], sale[0])
            )

            cursor.execute("delete from sales where id = %s", (sale_id,))
            conn.commit()
            print(f"продажа {sale_id} удалена")
    except Exception as e:
        conn.rollback()
        print(f"ошибка: {e}")
    finally:
        cursor.close()
        conn.close()

def update_user_role(user_id, new_role):
    conn = database.connect()
    cursor = conn.cursor()

    cursor.execute(
        "update users set role = %s where id = %s",
        (new_role, user_id)
    )

    conn.commit()
    cursor.close()
    conn.close()
    print(f"роль пользователя {user_id} изменена на {new_role}")