import threading
import time

from car_info import config
from car_info.state import State


class TempReader(threading.Thread):
    """温度センサーを読み続け、車内温度をstateに書き込むスレッド"""

    def __init__(self, state: State):
        super().__init__(daemon=True)
        self.state = state

    def run(self):
        # smbus2が入っていない環境(Macなど)でも、ほかの機能は動かす
        from car_info.temp.lm75 import LM75

        while True:
            try:
                sensor = LM75(config.TEMP_I2C_BUS, config.TEMP_I2C_ADDR)
            except Exception:
                self.state.update({"cabin_temp_status": "未接続", "cabin_temp": None})
                time.sleep(5)
                continue

            try:
                self.loop(sensor)
            except Exception as e:
                # 想定外のエラーでもスレッドを止めず、内容を表示して再試行する
                print(f"温度センサー読み取りエラー: {e!r}", flush=True)
                self.state.update({"cabin_temp_status": "エラー", "cabin_temp": None})
                sensor.close()
                time.sleep(5)

    def loop(self, sensor):
        while True:
            self.state.update({
                "cabin_temp_status": "受信中",
                "cabin_temp": round(sensor.read(), 1),  # 車内温度 [℃]
            })
            time.sleep(config.TEMP_READ_SEC)