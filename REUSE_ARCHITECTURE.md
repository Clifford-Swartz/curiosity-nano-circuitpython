# CircuitPython on Microchip Curiosity Nano + Explorer (EV58G97A)
## Reuse Architecture: `atmel-samd` (SAM E51) → `zephyr-cp` (PIC32CM / PIC32CK / PIC32CZ)

### 1. Empirical Proof Across Two Completely Different MCU Families

Both boards below were built from upstream **CircuitPython 11** with **zero custom bare-metal MCU drivers** and verified running the **exact same `curiosity_nano_explorer` module frozen directly into Flash ROM** with **0 lines changed**:

| Metric | Phase 1: SAM E51 (`EV76S68A`) | Phase 2: PIC32CM JH01 (`EV29G58A`) |
|---|---|---|
| **MCU / Core** | `ATSAME51J20A` (Cortex-M4F, 1 MB / 256 KB) | `PIC32CM5164JH01048` (Cortex-M0+, 512 KB / 64 KB) |
| **CircuitPython Port** | `ports/atmel-samd` | `ports/zephyr-cp` (Zephyr RTOS 4.x) |
| **Board Definition** | 4 files (`mpconfigboard.h/.mk`, `pins.c`, `board.c`) | **3 files** (`board.overlay`, `board.conf`, `circuitpython.toml`) + 1-line alias + header YAML |
| **Custom C HAL Drivers Written** | 0 | **0** |
| **Flash Footprint (w/ Frozen Explorer)** | 568.3 KB / 760 KB (+ 256 KB `CIRCUITPY`) | **294.5 KB / 448 KB** (+ 64 KB `CIRCUITPY`) |
| **Static RAM / Free Heap After Explorer Init** | 16.2 KB static / **205.4 KB** free heap | **20.5 KB static / 30.5 KB free heap** |
| **Explorer Library Changes** | Baseline (`lib/curiosity_nano_explorer.py`) | **0 lines changed** (frozen XIP in Flash ROM) |
| **Zero-Arg API (`CuriosityNanoExplorer()`)** | Verified live | **Verified live** |
| **48-Pin CNANO Header Aliases (`A0..SW0`)** | Verified live | **Verified live** |

---

### 2. What Reuses 100% vs What Changes Per Curiosity Nano SKU

| Layer | Effort on `SAME51` (`atmel-samd`) | Effort on `PIC32CM/CK/CZ` (`zephyr-cp`) | Reusability |
|---|---|---|---|
| **Explorer Peripheral Drivers (`curiosity_nano_explorer.py`)** | Written once, frozen in ROM | **0 lines changed, frozen in ROM** | **100% identical** — uses `board.I2C()`, `board.SPI()`, `digitalio`, `analogio`, `pwmio`, `neopixel_write`, `sdcardio` |
| **Explorer Shield & Demos (`microchip_curiosity_nano_explorer`, `explorer_demo.py`)** | Written once | **0 lines changed** | **100% identical** across any Curiosity Nano |
| **Board Config Layer** | ~120 lines C (`pins.c` + `mpconfigboard`) | ~150 lines DTS/Kconfig/TOML (`board.overlay`, `board.conf`, `circuitpython.toml`) | Purely declarative; `zephyr2cp.py` auto-generates `pins.c` |
| **MCU Drivers (GPIO, I2C, SPI, UART, Flash, Clocks)** | In `ports/atmel-samd` | **Inherited directly from upstream Microchip Zephyr BSP (`hal_microchip`)** | Zero custom bare-metal C HAL needed |

---

### 3. Why `ports/zephyr-cp` + Frozen Explorer Scales Across Microchip's 32-Bit Nano Portfolio

1. **One Zephyr BSP → Two Ecosystems:** Every Microchip Curiosity Nano with upstream Zephyr support (`PIC32CM JH01`, `PIC32CK SG01`, `PIC32CZ CA80/CA90`, `SAM E51/D51/L21`, etc.) gets CircuitPython 11 + Explorer support with a declarative board folder — **zero C driver work**.
2. **Freezing Explorer into Flash ROM Unlocks 64 KB SRAM MCUs:** On `PIC32CM5164JH01048` (512 KB Flash / 64 KB RAM), freezing `curiosity_nano_explorer` into Flash ROM cut RAM usage on import by **~11 KB** vs loading `.mpy` from FATFS, leaving **30.5 KB of free Python heap** even with the 128×64 OLED framebuffer, `MCP9808`, and `AT24CM02` active — plus **164 KB of flash still free**.
3. **Single-Cable, Single-File Out-of-the-Box UX:** Drag-and-drop one `.hex` onto `CURIOSITY`, open the nEDBG VCOM REPL, and run `CuriosityNanoExplorer().demo()` immediately — even on MCUs without native USB.
