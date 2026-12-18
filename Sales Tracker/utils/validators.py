VALID_ROLES = ("admin", "user")


def calculate_total(price, quantity):
    """Считает сумму продажи: цена умножить на количество"""
    if quantity <= 0:
        raise ValueError("Количество должно быть больше 0")
    if price < 0:
        raise ValueError("Цена не может быть отрицательной")
    return price * quantity


def is_valid_role(role):
    """Проверяет, что роль одна из разрешённых"""
    return role in VALID_ROLES