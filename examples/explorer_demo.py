# SPDX-FileCopyrightText: 2026 Clifford Swartz
# SPDX-License-Identifier: MIT
"""
Drop-in code.py demo for Microchip Curiosity Nano + Curiosity Nano Explorer (EV58G97A).
Runs unchanged on SAM E51 (ports/atmel-samd) and PIC32CM JH01 (ports/zephyr-cp) because
`curiosity_nano_explorer` is frozen directly into both firmware images!
"""

import time
import board
import digitalio
from curiosity_nano_explorer import CuriosityNanoExplorer

# On-board Curiosity Nano LED0 & SW0 (standard names across both SAM E51 & PIC32CM JH01)
led0 = digitalio.DigitalInOut(board.LED0)
led0.direction = digitalio.Direction.OUTPUT
led0.value = True  # off (active-low)

sw0 = digitalio.DigitalInOut(board.SW0)
sw0.direction = digitalio.Direction.INPUT
sw0.pull = digitalio.Pull.UP

# Auto-detects board.I2C() and probes all Explorer I2C peripherals (DS50003716B)
pot_pin = getattr(board, "A0", None)
exp = CuriosityNanoExplorer(pot_pin=pot_pin)

print("=== Curiosity Nano Explorer Probe ===")
print(exp.probe_summary())

step = 0
while True:
    led0.value = (step % 2 == 0)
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
        exp.oled.text("MICROCHIP EXPLORER", 0, 0)
        exp.oled.hline(0, 10, 128, 1)
        if temp is not None:
            exp.oled.text("TEMP: %.2f C" % temp, 0, 14)
        if prox is not None:
            exp.oled.text("PROX:%d ALS:%d" % (prox, lux), 0, 26)
        if pot_v is not None:
            exp.oled.text("POT : %.2f V" % pot_v, 0, 38)
        exp.oled.text("IN  : " + (" ".join(active_btns)[:14] or "NONE"), 0, 52)
        exp.oled.show()

    step += 1
    time.sleep(0.15)
