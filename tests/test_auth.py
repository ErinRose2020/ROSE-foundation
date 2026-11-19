from auth import hash_password, verify_password

def test_right_password():
    password = "TestPassword123!"
    hash = hash_password(password)
    result = verify_password(password, hash)
    assert result is True

def test_wrong_password():
    password = "TestPassword123!"
    hash = hash_password(password)
    result = verify_password("Somethingelse@123", hash)
    assert result is False

def test_none_password():
    assert verify_password(None, None) is False

