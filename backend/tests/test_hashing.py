from app.auth.hashing import hash_password, verify_password


def test_hash_is_not_the_password_and_is_salted():
    first = hash_password("correct horse battery")
    second = hash_password("correct horse battery")
    assert "correct horse" not in first
    assert first.startswith("$argon2id$")
    assert first != second  # random salt per hash


def test_verify_accepts_right_and_rejects_wrong_password():
    stored = hash_password("correct horse battery")
    assert verify_password("correct horse battery", stored)
    assert not verify_password("wrong password", stored)


def test_verify_with_no_user_is_false():
    assert not verify_password("anything", None)
