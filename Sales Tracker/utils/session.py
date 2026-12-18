# Хранит логин текущего пользователя, чтобы писать его в журнал действий
_current_username = None


def set_username(username):
    global _current_username
    _current_username = username


def get_username():
    return _current_username


def clear():
    global _current_username
    _current_username = None