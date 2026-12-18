from car_info.temp.lm75 import to_celsius


def test_plus():
    assert to_celsius(0x19, 0x00) == 25.0
    assert to_celsius(0x14, 0xA0) == 20.625  # 実機で読めた値


def test_minus():
    assert to_celsius(0xE7, 0x00) == -25.0
    assert to_celsius(0xFF, 0xF0) == -0.0625


def test_zero():
    assert to_celsius(0x00, 0x00) == 0.0