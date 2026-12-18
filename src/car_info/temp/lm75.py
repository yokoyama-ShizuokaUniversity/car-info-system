from smbus2 import SMBus

TEMP_REG = 0x00   # 温度レジスタ(2バイト)
LSB_C = 0.0625    # 12ビットの1目盛り [℃]


def to_celsius(msb: int, lsb: int) -> float:
    """温度レジスタの2バイト → ℃"""
    v = ((msb << 8) | lsb) >> 4  # 12ビット(左詰め)
    if v > 2047:
        v -= 4096                # 符号付きに変換
    return v * LSB_C


class LM75:
    """温度センサー PJ85775(LM75互換・I2C)の読み取り"""

    def __init__(self, bus: int = 1, addr: int = 0x48):
        self.addr = addr
        self.bus = SMBus(bus)
        try:
            self.read()  # 識別番号がないので、1回読めるかで接続を確かめる
        except OSError:
            self.bus.close()
            raise

    def read(self) -> float:
        """温度 [℃]"""
        # read_word_data は上位・下位のバイトが逆になるので使わない
        msb, lsb = self.bus.read_i2c_block_data(self.addr, TEMP_REG, 2)
        return to_celsius(msb, lsb)

    def close(self):
        self.bus.close()