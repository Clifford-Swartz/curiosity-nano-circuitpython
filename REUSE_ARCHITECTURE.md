# CircuitPython on Microchip Curiosity Nano + Explorer (EV58G97A)
## Reuse Architecture: `atmel-samd` (SAM E51) → `zephyr-cp` (PIC32CM / PIC32CK / PIC32CZ)

### 1. Empirical Proof Across Two Completely Different MCU Families

Both boards below were built from upstream **CircuitPython 11** with **zero custom bare-metal HAL drivers** and verified running the **exact same `lib/curiosity_nano_explorer.py`** with **0 lines changed**:

| Metric | Phase 1: SAM E51 (`EV76S68A`) | Phase 2: PIC32CM JH01 (`EV29G58A`) |
|---|---|---|
| **MCU / Core** | `ATSAME51J20A` (Cortex-M4F, 1 MB / 256 KB) | `PIC32CM5164JH01048` (Cortex-M0+, 512 KB / 64 KB) |
| **CircuitPython Port** | `ports/atmel-samd` | `ports/zephyr-cp` (Zephyr RTOS 4.x) |
| **Board Definition Size** | 4 files (`mpconfigboard.h/.mk`, `pins.c`, `board.c`) | **3 files** (`board.overlay`, `board.conf`, `circuitpython.toml`) + 1-line alias |
| **C Source Patches Required** | 0 | **0** |
| **Flash Footprint** | 565 KB / 760 KB (+ 256 KB `CIRCUITPY`) | **278.7 KB / 448 KB** (+ 64 KB `CIRCUITPY`) |
| **RAM Footprint** | ~246 KB free | **20.5 KB static / 36.9 KB Python VM heap** |
| **Explorer Library Changes** | Baseline (`lib/curiosity_nano_explorer.py`) | **0 lines changed** (`6.7 KB` `.mpy` bytecode) |
| **Verified Peripherals** | `SERCOM5` REPL, `SERCOM2` I²C (`MCP9808`, `SSD1306`, `AT24CM02`), `LED0`, `SW0`, USB CDC/MSC/HID/MIDI | `SERCOM1` REPL, `SERCOM0` I²C (`MCP9808`, `SSD1306`, `AT24CM02`), `LED0`, `SW0`, `NVMCTRL` `CIRCUITPY` FATFS |

---

### 2. What Reuses 100% vs What Changes Per Curiosity Nano SKU

| Layer | Effort on `SAME51` (`atmel-samd`) | Effort on `PIC32CM/CK/CZ` (`zephyr-cp`) | Reusability |
|---|---|---|---|
| **Explorer Peripheral Drivers (`curiosity_nano_explorer.py`)** | Written once | **0 lines changed** | **100% identical** — uses only `board.I2C()`, `board.SPI()`, `digitalio`, `analogio`, `neopixel_write` |
| **Application Demos (`explorer_demo.py`, workshops, labs)** | Written once | **0 lines changed** | **100% identical** across any Curiosity Nano |
| **Board Config Layer** | ~120 lines C (`pins.c` + `mpconfigboard`) | ~120 lines DTS/Kconfig/TOML (`board.overlay`, `board.conf`, `circuitpython.toml`) | Purely declarative; `zephyr2cp.py` auto-generates `pins.c` |
| **MCU Drivers (GPIO, I2C, SPI, UART, Flash, Clocks)** | In `ports/atmel-samd` | **Inherited directly from upstream Microchip Zephyr BSP** | Zero custom bare-metal C HAL needed |

---

### 3. Why `ports/zephyr-cp` Scales Across Microchip's Entire 32-Bit Nano Portfolio

1. **One Zephyr BSP → Two Ecosystems:** Every Microchip Curiosity Nano with upstream Zephyr support (`PIC32CM JH01`, `PIC32CK SG01`, `PIC32CZ CA80/CA90`, `SAM E51/D51/L21`, etc.) gets CircuitPython 11 with a ~120-line declarative board folder — **zero C driver work**.
2. **Even 512 KB / 64 KB Cortex-M0+ Parts Fit Comfortably:** By disabling unused USB/displayio/ulab modules in `circuitpython.toml` and shipping Explorer drivers as precompiled `.mpy` bytecode (`6.7 KB`), CircuitPython 11 + Zephyr RTOS + internal `CIRCUITPY` FAT filesystem + Explorer OLED/sensor stack runs with **180 KB flash and 10+ KB heap still to spare** on `PIC32CM5164JH01048`.
3. **Single-Cable nEDBG Out-of-the-Box UX:** Linking directly at `0x00000000` (no MCUboot/UF2 prerequisite) and routing the CircuitPython REPL over each board's nEDBG Virtual COM UART means every Curiosity Nano works out of the box with a single Micro-USB cable — even on MCUs without native USB.
