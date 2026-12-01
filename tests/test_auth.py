from auth import hash_password, verify_password, is_allowed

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

def test_none_password_with_real_hash():
    stored_hash = hash_password("TestPassword123!")
    assert verify_password(None, stored_hash) is False


def test_unknown_algorithm_is_rejected():
    assert verify_password("TestPassword123!", "md5$1000$salt$abc") is False


def test_bad_iteration_count_is_rejected():
    assert verify_password("TestPassword123!", "pbkdf2_sha256$abc$salt$abc") is False


def test_hash_uses_600000_iterations():
    stored_hash = hash_password("TestPassword123!")
    assert stored_hash.split("$")[1] == "600000"


def test_wrong_shape_is_rejected():
    assert verify_password("TestPassword123!", "abc") is False


def test_same_password_gives_different_hashes():
    assert hash_password("TestPassword123!") != hash_password("TestPassword123!")

def test_staff_blocked_from_organiser_pages():
    assert is_allowed("staff", ["organiser", "admin"]) is False

def test_organiser_allowed():
    assert is_allowed("organiser", ["organiser", "admin"]) is True

def test_not_logged_in_is_blocked():
    assert is_allowed(None, ["organiser", "admin"]) is False

