import pytest
import config
from security.input_validation import InputValidator

def test_validate_controller_id_valid():
    assert InputValidator.validate_controller_id(1) is True
    assert InputValidator.validate_controller_id(5) is True

def test_validate_controller_id_invalid_type():
    with pytest.raises(TypeError, match="must be an integer"):
        InputValidator.validate_controller_id("1")
    with pytest.raises(TypeError, match="must be an integer"):
        InputValidator.validate_controller_id(True)

def test_validate_controller_id_out_of_bounds():
    with pytest.raises(ValueError, match="between 1 and 5"):
        InputValidator.validate_controller_id(0)
    with pytest.raises(ValueError, match="between 1 and 5"):
        InputValidator.validate_controller_id(6)

def test_validate_threshold_valid():
    assert InputValidator.validate_threshold(2) is True
    assert InputValidator.validate_threshold(3) is True

def test_validate_threshold_invalid():
    with pytest.raises(TypeError, match="must be an integer"):
        InputValidator.validate_threshold(2.5)
    with pytest.raises(ValueError, match="between 2 and 5"):
        InputValidator.validate_threshold(1)

def test_validate_share_valid():
    valid_share = (1, 123456789)
    assert InputValidator.validate_share(valid_share) is True

def test_validate_share_invalid_format():
    with pytest.raises(TypeError, match="must be a tuple"):
        InputValidator.validate_share([1, 2])
    with pytest.raises(TypeError, match="must be a tuple"):
        InputValidator.validate_share((1,))

def test_validate_share_invalid_x():
    with pytest.raises(ValueError, match="between 1 and 5"):
        InputValidator.validate_share((6, 12345))

def test_validate_share_invalid_y():
    with pytest.raises(ValueError, match="must be in the field"):
        InputValidator.validate_share((1, -1))
        
    with pytest.raises(ValueError, match="must be in the field"):
        InputValidator.validate_share((1, config.PRIME_P))

def test_validate_token_valid():
    assert InputValidator.validate_token("token-sub-a") is True

def test_validate_token_invalid():
    with pytest.raises(TypeError, match="must be a string"):
        InputValidator.validate_token(12345)
    with pytest.raises(ValueError, match="cannot be empty"):
        InputValidator.validate_token("   ")