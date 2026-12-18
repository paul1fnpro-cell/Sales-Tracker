from utils import session


def test_username_is_stored():
    session.set_username("sultan")
    assert session.get_username() == "sultan"


def test_clear_removes_username():
    session.set_username("sultan")
    session.clear()
    assert session.get_username() is None