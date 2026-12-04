# SPDX-FileCopyrightText: 2026 Cliff Swartz / Microchip
# SPDX-License-Identifier: MIT
"""
Curiosity Nano Explorer (EV58G97A, DS50003716B) — Port-Agnostic CircuitPython Driver Library.

Works unchanged across ANY CircuitPython-capable Curiosity Nano:
  - SAM E51 Curiosity Nano (EV76S68A) via ports/atmel-samd
  - PIC32CM / PIC32CK / PIC32CZ Curiosity Nano via ports/zephyr-cp

Zero external library dependencies required on CIRCUITPY.
All I2C addresses and sense resistors match Microchip DS50003716B:
  - 0x10 : PAC1944 quad power monitor (S500 connected; 51.0 / 0.075 / 0.050 / 0.220 ohm)
  - 0x1C : MCP9808 temperature sensor (+/-0.25 C)
  - 0x24 : MCP23008 #2 (5-way joystick GP0-GP4 + 3x tactile/touch buttons GP5-GP7)
  - 0x25 : MCP23008 #1 (8x yellow LED row, active-low)
  - 0x3D : SSD1306 128x64 OLED display (0x3C if A0 grounded)
  - 0x51 : VCNL4200 proximity + ambient light sensor
  - 0x54..0x57 : AT24CM02 2 Mb I2C EEPROM
  - 0x58 : ATECC608B-MAH4I CryptoAuthentication secure element
"""

import time
import board
import busio
import digitalio

try:
    import analogio
except ImportError:
    analogio = None

try:
    import pwmio
except ImportError:
    pwmio = None

try:
    import neopixel_write
except ImportError:
    neopixel_write = None


# ── Compact 5x7 uppercase/digits/symbol bitmap font (zero external font files) ──
_FONT5X7 = {
    " ": (0x00, 0x00, 0x00, 0x00, 0x00),
    "!": (0x00, 0x00, 0x5F, 0x00, 0x00),
    "%": (0x23, 0x13, 0x08, 0x64, 0x62),
    "(": (0x00, 0x1C, 0x22, 0x41, 0x00),
    ")": (0x00, 0x41, 0x22, 0x1C, 0x00),
    "+": (0x08, 0x08, 0x3E, 0x08, 0x08),
    ",": (0x00, 0x50, 0x30, 0x00, 0x00),
    "-": (0x08, 0x08, 0x08, 0x08, 0x08),
    ".": (0x00, 0x60, 0x60, 0x00, 0x00),
    "/": (0x20, 0x10, 0x08, 0x04, 0x02),
    "0": (0x3E, 0x51, 0x49, 0x45, 0x3E),
    "1": (0x00, 0x42, 0x7F, 0x40, 0x00),
    "2": (0x42, 0x61, 0x51, 0x49, 0x46),
    "3": (0x21, 0x41, 0x45, 0x4B, 0x31),
    "4": (0x18, 0x14, 0x12, 0x7F, 0x10),
    "5": (0x27, 0x45, 0x45, 0x45, 0x39),
    "6": (0x3C, 0x4A, 0x49, 0x49, 0x30),
    "7": (0x01, 0x71, 0x09, 0x05, 0x03),
    "8": (0x36, 0x49, 0x49, 0x49, 0x36),
    "9": (0x06, 0x49, 0x49, 0x29, 0x1E),
    ":": (0x00, 0x36, 0x36, 0x00, 0x00),
    "=": (0x14, 0x14, 0x14, 0x14, 0x14),
    "?": (0x02, 0x01, 0x51, 0x09, 0x06),
    "A": (0x7E, 0x11, 0x11, 0x11, 0x7E),
    "B": (0x7F, 0x49, 0x49, 0x49, 0x36),
    "C": (0x3E, 0x41, 0x41, 0x41, 0x22),
    "D": (0x7F, 0x41, 0x41, 0x22, 0x1C),
    "E": (0x7F, 0x49, 0x49, 0x49, 0x41),
    "F": (0x7F, 0x09, 0x09, 0x09, 0x01),
    "G": (0x3E, 0x41, 0x49, 0x49, 0x7A),
    "H": (0x7F, 0x08, 0x08, 0x08, 0x7F),
    "I": (0x00, 0x41, 0x7F, 0x41, 0x00),
    "J": (0x20, 0x40, 0x41, 0x3F, 0x01),
    "K": (0x7F, 0x08, 0x14, 0x22, 0x41),
    "L": (0x7F, 0x40, 0x40, 0x40, 0x40),
    "M": (0x7F, 0x02, 0x0C, 0x02, 0x7F),
    "N": (0x7F, 0x04, 0x08, 0x10, 0x7F),
    "O": (0x3E, 0x41, 0x41, 0x41, 0x3E),
    "P": (0x7F, 0x09, 0x09, 0x09, 0x06),
    "Q": (0x3E, 0x41, 0x51, 0x21, 0x5E),
    "R": (0x7F, 0x09, 0x19, 0x29, 0x46),
    "S": (0x46, 0x49, 0x49, 0x49, 0x31),
    "T": (0x01, 0x01, 0x7F, 0x01, 0x01),
    "U": (0x3F, 0x40, 0x40, 0x40, 0x3F),
    "V": (0x1F, 0x20, 0x40, 0x20, 0x1F),
    "W": (0x3F, 0x40, 0x38, 0x40, 0x3F),
    "X": (0x63, 0x14, 0x08, 0x14, 0x63),
    "Y": (0x07, 0x08, 0x70, 0x08, 0x07),
    "Z": (0x61, 0x51, 0x49, 0x45, 0x43),
    "_": (0x40, 0x40, 0x40, 0x40, 0x40),
}


def _i2c_write(i2c, addr, data):
    while not i2c.try_lock():
        pass
    try:
        i2c.writeto(addr, data)
    finally:
        i2c.unlock()


def _i2c_writeto_then_readfrom(i2c, addr, out_buf, in_buf):
    while not i2c.try_lock():
        pass
    try:
        i2c.writeto_then_readfrom(addr, out_buf, in_buf)
    finally:
        i2c.unlock()


class MCP23008:
    """Minimal MCP23008 I2C 8-bit GPIO expander (shadowed OLAT avoids Explorer 1.8V LED RMW errata)."""

    REG_IODIR = 0x00
    REG_GPPU = 0x06
    REG_GPIO = 0x09
    REG_OLAT = 0x0A

    def __init__(self, i2c, address):
        self._i2c = i2c
        self.address = address
        self._buf = bytearray(2)
        self._in = bytearray(1)
        self._olat = 0xFF

    def write_reg(self, reg, val):
        self._buf[0] = reg
        self._buf[1] = val & 0xFF
        _i2c_write(self._i2c, self.address, self._buf)

    def read_reg(self, reg):
        self._buf[0] = reg
        _i2c_writeto_then_readfrom(self._i2c, self.address, memoryview(self._buf)[:1], self._in)
        return self._in[0]

    def configure_outputs(self, initial_olat=0xFF):
        self._olat = initial_olat & 0xFF
        self.write_reg(self.REG_OLAT, self._olat)
        self.write_reg(self.REG_IODIR, 0x00)

    def configure_inputs(self, pullups=0xFF):
        self.write_reg(self.REG_IODIR, 0xFF)
        self.write_reg(self.REG_GPPU, pullups & 0xFF)

    def set_leds_mask(self, active_high_mask):
        """Set 8 active-low LEDs using bit=1 for ON (bit 0..7)."""
        self._olat = (~active_high_mask) & 0xFF
        self.write_reg(self.REG_OLAT, self._olat)

    def set_led(self, index, on):
        if on:
            self._olat &= ~(1 << index)
        else:
            self._olat |= (1 << index)
        self.write_reg(self.REG_OLAT, self._olat)

    def read_active_low_mask(self):
        return (~self.read_reg(self.REG_GPIO)) & 0xFF


class MCP9808:
    """MCP9808 +/-0.25 C I2C temperature sensor (Explorer default address 0x1C)."""

    def __init__(self, i2c, address=0x1C):
        self._i2c = i2c
        self.address = address
        self._reg = bytearray(1)
        self._in = bytearray(2)

    @property
    def temperature_c(self):
        self._reg[0] = 0x05  # TA register
        _i2c_writeto_then_readfrom(self._i2c, self.address, self._reg, self._in)
        raw = ((self._in[0] & 0x1F) << 8) | self._in[1]
        if raw & 0x1000:
            raw -= 0x2000
        return raw * 0.0625


class VCNL4200:
    """VCNL4200 proximity (up to 1.5 m) and 16-bit ambient light sensor (0x51)."""

    def __init__(self, i2c, address=0x51):
        self._i2c = i2c
        self.address = address
        self._in = bytearray(2)
        # Enable ALS (IT=100ms, ALS_SD=0) and PS (16-bit, PS_SD=0, 200mA LED)
        _i2c_write(i2c, address, bytes((0x00, 0x40, 0x00)))
        _i2c_write(i2c, address, bytes((0x03, 0x0A, 0x08)))
        _i2c_write(i2c, address, bytes((0x04, 0x00, 0x07)))

    def _read16(self, cmd):
        _i2c_writeto_then_readfrom(self._i2c, self.address, bytes((cmd,)), self._in)
        return self._in[0] | (self._in[1] << 8)

    @property
    def proximity(self):
        return self._read16(0x08)

    @property
    def ambient_light(self):
        return self._read16(0x09)


class PAC1944:
    """PAC1944 quad power monitor with exact EV58G97A DS50003716B Table 4-3 sense resistors."""

    # Channel index (1..4) -> (name, sense_ohms)
    CHANNELS = (
        ("CNANO_P3V3_uA", 51.0),
        ("P3V3", 0.075),
        ("P5V0", 0.050),
        ("CNANO_P3V3_mA", 0.220),
    )

    def __init__(self, i2c, address=0x10):
        self._i2c = i2c
        self.address = address
        self._in = bytearray(2)

    def refresh(self):
        _i2c_write(self._i2c, self.address, b"\x00")
        time.sleep(0.002)

    def _read16_be(self, reg):
        _i2c_writeto_then_readfrom(self._i2c, self.address, bytes((reg,)), self._in)
        return (self._in[0] << 8) | self._in[1]

    def read_rails(self):
        """Returns list of dicts: {name, volts, milliamps, milliwatts}."""
        self.refresh()
        out = []
        for idx, (name, r_sense) in enumerate(self.CHANNELS):
            vbus = self._read16_be(0x07 + idx) * (9.0 / 65536.0)
            vsense = self._read16_be(0x0B + idx) * (0.100 / 65536.0)
            current_ma = (vsense / r_sense) * 1000.0
            out.append({
                "name": name,
                "volts": vbus,
                "milliamps": current_ma,
                "milliwatts": vbus * current_ma,
            })
        return out


class AT24CM02:
    """AT24CM02 2 Mb (256 KiB) I2C EEPROM (7-bit addresses 0x54..0x57)."""

    def __init__(self, i2c, base_address=0x54):
        self._i2c = i2c
        self.base_address = base_address

    def read(self, mem_addr, length):
        dev = self.base_address | ((mem_addr >> 16) & 0x03)
        addr_hi_lo = bytes(((mem_addr >> 8) & 0xFF, mem_addr & 0xFF))
        out = bytearray(length)
        _i2c_writeto_then_readfrom(self._i2c, dev, addr_hi_lo, out)
        return bytes(out)

    def write_page(self, mem_addr, data):
        dev = self.base_address | ((mem_addr >> 16) & 0x03)
        payload = bytes(((mem_addr >> 8) & 0xFF, mem_addr & 0xFF)) + bytes(data)
        _i2c_write(self._i2c, dev, payload)
        time.sleep(0.01)


class SSD1306:
    """Zero-dependency 128x64 I2C SSD1306 OLED framebuffer driver (Explorer default 0x3D)."""

    def __init__(self, i2c, address=0x3D, width=128, height=64):
        self._i2c = i2c
        self.address = address
        self.width = width
        self.height = height
        self.pages = height // 8
        self.buf = bytearray(width * self.pages)
        init_cmds = (
            0xAE, 0x20, 0x00, 0x40, 0xA1, 0xA8, height - 1,
            0xC8, 0xD3, 0x00, 0xDA, 0x12, 0xD5, 0x80, 0xD9, 0xF1,
            0xDB, 0x30, 0x81, 0xCF, 0xA4, 0xA6, 0x8D, 0x14, 0xAF,
        )
        for c in init_cmds:
            _i2c_write(self._i2c, self.address, bytes((0x00, c)))
        self.fill(0)
        self.show()

    def fill(self, color):
        val = 0xFF if color else 0x00
        for i in range(len(self.buf)):
            self.buf[i] = val

    def pixel(self, x, y, color=1):
        if 0 <= x < self.width and 0 <= y < self.height:
            idx = x + (y >> 3) * self.width
            bit = 1 << (y & 7)
            if color:
                self.buf[idx] |= bit
            else:
                self.buf[idx] &= ~bit

    def hline(self, x, y, w, color=1):
        for dx in range(w):
            self.pixel(x + dx, y, color)

    def text(self, s, x, y, color=1):
        cx = x
        for ch in s.upper():
            glyph = _FONT5X7.get(ch, _FONT5X7[" "])
            for col in range(5):
                bits = glyph[col]
                for row in range(7):
                    if bits & (1 << row):
                        self.pixel(cx + col, y + row, color)
            cx += 6

    def show(self):
        _i2c_write(self._i2c, self.address, bytes((0x00, 0x21, 0, self.width - 1)))
        _i2c_write(self._i2c, self.address, bytes((0x00, 0x22, 0, self.pages - 1)))
        chunk = bytearray(17)
        chunk[0] = 0x40
        for off in range(0, len(self.buf), 16):
            chunk[1:] = self.buf[off:off + 16]
            _i2c_write(self._i2c, self.address, chunk)


class MCP4821:
    """MCP4821 12-bit SPI DAC (drives Explorer Class-D speaker amp by default)."""

    def __init__(self, spi, cs_pin, gain_2x=False):
        self._spi = spi
        self._cs = digitalio.DigitalInOut(cs_pin)
        self._cs.direction = digitalio.Direction.OUTPUT
        self._cs.value = True
        self._gain_bit = 0x0000 if gain_2x else 0x2000
        self._buf = bytearray(2)

    def write(self, value_12bit):
        word = 0x1000 | self._gain_bit | (value_12bit & 0x0FFF)
        self._buf[0] = (word >> 8) & 0xFF
        self._buf[1] = word & 0xFF
        while not self._spi.try_lock():
            pass
        try:
            self._spi.configure(baudrate=8_000_000, phase=0, polarity=0)
            self._cs.value = False
            self._spi.write(self._buf)
            self._cs.value = True
        finally:
            self._spi.unlock()


class WS2812Strip:
    """8x WS2812B addressable RGB LEDs on Explorer (via MCP6561 level translator)."""

    def __init__(self, pin, count=8):
        self.count = count
        self._pin = digitalio.DigitalInOut(pin)
        self._pin.direction = digitalio.Direction.OUTPUT
        self._buf = bytearray(count * 3)

    def set_pixel(self, idx, r, g, b):
        if 0 <= idx < self.count:
            off = idx * 3
            self._buf[off] = g & 0xFF
            self._buf[off + 1] = r & 0xFF
            self._buf[off + 2] = b & 0xFF

    def fill(self, r, g, b):
        for i in range(self.count):
            self.set_pixel(i, r, g, b)

    def show(self):
        if neopixel_write is not None:
            neopixel_write.neopixel_write(self._pin, self._buf)


class CuriosityNanoExplorer:
    """
    Unified high-level interface for Microchip Curiosity Nano Explorer (EV58G97A).
    Automatically probes I2C peripherals and gracefully skips any isolated by S500 or unjumpered.
    """

    def __init__(
        self,
        i2c=None,
        spi=None,
        neopixel_pin=None,
        pot_pin=None,
        dac_cs_pin=None,
        frequency=400_000,
    ):
        self.i2c = i2c if i2c is not None else busio.I2C(board.SCL, board.SDA, frequency=frequency)
        self.spi = spi

        # Probe I2C bus
        while not self.i2c.try_lock():
            pass
        try:
            self.detected_i2c = set(self.i2c.scan())
        finally:
            self.i2c.unlock()

        # Onboard I2C peripherals (DS50003716B)
        self.led_expander = None
        if 0x25 in self.detected_i2c:
            self.led_expander = MCP23008(self.i2c, 0x25)
            self.led_expander.configure_outputs(initial_olat=0xFF)

        self.input_expander = None
        if 0x24 in self.detected_i2c:
            self.input_expander = MCP23008(self.i2c, 0x24)
            self.input_expander.configure_inputs(pullups=0xFF)

        self.temp_sensor = MCP9808(self.i2c, 0x1C) if 0x1C in self.detected_i2c else None
        self.prox_sensor = VCNL4200(self.i2c, 0x51) if 0x51 in self.detected_i2c else None
        self.power_monitor = PAC1944(self.i2c, 0x10) if 0x10 in self.detected_i2c else None
        self.eeprom = AT24CM02(self.i2c, 0x54) if 0x54 in self.detected_i2c else None
        self.has_atecc608b = 0x58 in self.detected_i2c

        self.oled = None
        if 0x3D in self.detected_i2c:
            self.oled = SSD1306(self.i2c, 0x3D)
        elif 0x3C in self.detected_i2c:
            self.oled = SSD1306(self.i2c, 0x3C)

        # Optional remappable direct/SPI peripherals
        self.neopixels = WS2812Strip(neopixel_pin, 8) if neopixel_pin is not None else None
        self.pot = analogio.AnalogIn(pot_pin) if (pot_pin is not None and analogio is not None) else None
        self.dac = MCP4821(self.spi, dac_cs_pin) if (self.spi is not None and dac_cs_pin is not None) else None

    def read_inputs(self):
        """Read 5-way joystick (GP0..GP4) + 3 tactile/touch buttons (GP5..GP7) from MCP23008 #2."""
        if self.input_expander is None:
            return {}
        m = self.input_expander.read_active_low_mask()
        return {
            "up": bool(m & 0x01),
            "left": bool(m & 0x02),
            "down": bool(m & 0x04),
            "right": bool(m & 0x08),
            "push": bool(m & 0x10),
            "btn1": bool(m & 0x20),
            "btn2": bool(m & 0x40),
            "btn3": bool(m & 0x80),
        }

    def set_led_row(self, mask):
        """Set 8 yellow LEDs (bit 0..7, 1 = ON)."""
        if self.led_expander is not None:
            self.led_expander.set_leds_mask(mask)

    def read_pot_volts(self):
        if self.pot is None:
            return None
        return (self.pot.value * self.pot.reference_voltage) / 65535.0
