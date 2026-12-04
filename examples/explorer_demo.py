# SPDX-FileCopyrightText: 2026 Cliff Swartz / Microchip
# SPDX-License-Identifier: MIT
"""
Drop-in code.py demo for SAM E51 Curiosity Nano (EV76S68A) + Curiosity Nano Explorer (EV58G97A).
Identical script runs unchanged on PIC32CM / PIC32CK / PIC32CZ Curiosity Nano under zephyr-cp.
"""

import time
import board
import digitalio
from curiosity_nano_explorer import CuriosityNanoExplorer

# On-board Nano LED0 (PA14, active-low) & SW0 (PA15, active-low, internal pull-up)
led0 = digitalio.DigitalInOut(board.LED0)
led0.direction = digitalio.Direction.OUTPUT
led0.value = True  # off (active-low)

sw0 = digitalio.DigitalInOut(board.SW0)
sw0.direction = digitalio.Direction.INPUT
sw0.pull = digitalio.Pull.UP

# Auto-probe every Explorer I2C peripheral over board.SCL/board.SDA
# Pass neopixel_pin=board.PA10 / pot_pin=board.A0 if wired on the Explorer remapping area.
exp = CuriosityNanoExplorer(pot_pin=board.A0)

print("=== Curiosity Nano Explorer Probe ===")
print("Detected I2C:", [hex(a) for a in sorted(exp.detected_i2c)])
print("OLED:", exp.oled is not None, "| MCP9808:", exp.temp_sensor is not None,
      "| VCNL4200:", exp.prox_sensor is not None, "| PAC1944:", exp.power_monitor is not None,
      "| ATECC608B:", exp.has_atecc608b)

step = 0
while True:
    led0.value = (step % 2 == 0)

    # Sweep 8 yellow LEDs on MCP23008 (0x25)
    exp.set_led_row(1 << (step & 7))

    inp = exp.read_inputs()
    temp = exp.temp_sensor.temperature_c if exp.temp_sensor else None
    prox = exp.prox_sensor.proximity if exp.prox_sensor else None
    lux = exp.prox_sensor.ambient_light if exp.prox_sensor else None
    pot_v = exp.read_pot_volts()

    active_btns = [k.upper() for k, v in inp.items() if v]
    if not sw0.value:
        active_btns.append("SW0")

    if exp.oled:
        exp.oled.fill(0)
        exp.oled.text("MICROCHIP CNANO CP", 0, 0)
        exp.oled.hline(0, 10, 128, 1)
        if temp is not None:
            exp.oled.text(f"TEMP: {temp:5.2f} C", 0, 14)
        if prox is not None:
            exp.oled.text(f"PROX:{prox:5d} ALS:{lux:4d}", 0, 26)
        if pot_v is not None:
            exp.oled.text(f"POT : {pot_v:4.2f} V", 0, 38)
        exp.oled.text("IN  : " + (" ".join(active_btns)[:14] or "NONE"), 0, 52)
        exp.oled.show()

    print(
        f"[{step:04d}] T={temp}C PROX={prox} ALS={lux} POT={pot_v:.2f}V IN={active_btns}"
        if pot_v is not None else f"[{step:04d}] T={temp}C IN={active_btns}"
    )

    step += 1
    time.sleep(0.15)
