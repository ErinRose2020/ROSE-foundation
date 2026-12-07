from logic import validate_registration

def reg(**changes):
    values = dict(name="Jane Doe", phone="012-3456789", age_range="30-39", screened_before=0, consent=True)
    values.update(changes)
    return validate_registration(**values)

def test_valid_registration_no_problems():
    assert reg() == []

def test_missing_name_rejected():
    assert reg(name="") != []

def test_blank_name_rejected():
    assert reg(name="  ") != []

def test_missing_phone_rejected():
    assert reg(phone="") != []

def test_letters_phone_rejected():
    assert reg(phone="012345abcd") != []

def test_short_phone_rejected():
    assert reg(phone="012345") != []

def test_long_phone_rejected():
    assert reg(phone="012345678910111213") != []

def test_plus_60_phone_accepted():
    assert reg(phone="+60 123456789") == []

def test_missing_age_range_rejected():
    assert reg(age_range=None) != []

def test_unknown_age_range_rejected():
    assert reg(age_range="200") != []

def test_screened_before_answered():
    assert reg(screened_before=None) != []

def test_screened_before_yes_accepted():
    assert reg(screened_before=1) == []

def test_no_consent_rejected():
    assert reg(consent=False) != []

def test_problem_reports():
    assert len(reg(name="", consent=False)) == 2