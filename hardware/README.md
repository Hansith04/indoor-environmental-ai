# Phase 5 / Step 10 — local physical bench prototype (authored, untested)

Independent development branch; never switch, pull or modify the frozen Codespace. Use a separate local Windows checkout. User reports ESP32, DHT22, BH1750 and breadboard matching illustrative images; exact pins, board type, voltage/pull-ups and functionality not verified. No wiring until actual labels checked. No damaged PMS7003 power and no CO2/PM reconstruction.

Provisional firmware uses classic generic ESP32 GPIO4 (DHT), GPIO21 SDA and GPIO22 SCL; not universal across ESP32 variants. Confirm actual board and breakout voltage/pinout, DHT pull-up, I2C address and pull-ups before connecting. For staged tests enable one sensor at a time via ENABLE_DHT/ENABLE_LIGHT; only after both work enable both. Arduino IDE with Espressif ESP32 board package, Adafruit DHT sensor library (and Unified Sensor dependency), Christopher Laws BH1750 library. Record actual versions at compile. References: https://docs.espressif.com/projects/arduino-esp32/en/latest/libraries/i2c.html ; https://github.com/adafruit/DHT-sensor-library ; https://github.com/claws/BH1750 . Default 0x23 provisional; verify ADD configuration. Firmware compile and real USB test pending.

Serial at 115200 baud; JSON packet, sequence and uptime; approximately 5 seconds plus read overhead, not an exact sampling grid. Null on invalid/disabled sensor; zero lux is a possible measured value. Sensor range screens are not calibration. USB bridge uses existing validated SQLite store and separate ignored bench DB per session. Timestamp is host receipt proxy, not synchronized acquisition time; use for latest-reading demonstration, not strict replay window or compliance claims. No external API, credentials, reference labels or historical measurements. Device reset/gap/malformed packet stops capture; preserve partial database. Initial boot text ignored before first valid packet. Physical observations and synthetic fixtures must remain distinct.

From separate local checkout:
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install pyserial
.\.venv\Scripts\python.exe -m unittest discover -s hardware/local_bridge -p "test_collect.py" -v
```
Only after board identification, compile, upload, staged sensor tests and actual COM port confirmed (close Arduino Serial Monitor before bridge):
```powershell
.\.venv\Scripts\python.exe hardware/local_bridge/collect.py --port COMX --room bench --samples 12
```
COMX is a placeholder. Do not label home/bench data as lecture-hall measurements. Test expected five synthetic tests, actual results pending. Verify real readings and nulls; no claim of calibration, physical measurements or integration with AI/dashboard yet. No paid services.
