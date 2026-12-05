# CircuitPython 11 for Microchip Curiosity Nano + Explorer (EV58G97A)

Turnkey **CircuitPython 11** firmware images for two Microchip 32-bit Curiosity Nano families — **with the full Curiosity Nano Explorer (`EV58G97A`, DS50003716B) driver suite frozen directly into Flash ROM on both boards** (zero file copying, zero external libraries, zero-argument `CuriosityNanoExplorer()`):

| Board | MCU | Core / Memory | CircuitPython Port | Flash Used | Free Python Heap (After Explorer Init) | Flashable Binary (Explorer Built-In) |
|---|---|---|---|---|---|---|
| **SAM E51 Curiosity Nano** (`EV76S68A`) | `ATSAME51J20A` | Cortex-M4F @ 120 MHz · 1 MB / 256 KB | `ports/atmel-samd` | 568.5 KB / 760 KB (+ 256 KB `CIRCUITPY`) | **205.8 KB** | [`circuitpython-same51-cnano-nedbg.hex`](dist/circuitpython-same51-cnano-nedbg.hex) |
| **PIC32CM JH01 Curiosity Nano+ Touch** (`EV29G58A`) | `PIC32CM5164JH01048` | Cortex-M0+ @ 48 MHz · 512 KB / 64 KB | `ports/zephyr-cp` | 299.5 KB / 448 KB (+ 64 KB `CIRCUITPY`) | **30.8 KB** | [`circuitpython-pic32cm-jh01-cnano.hex`](dist/circuitpython-pic32cm-jh01-cnano.hex) |

Both firmwares:
- Boot directly from `0x00000000` (drag-and-drop `.hex` onto the stock `CURIOSITY` nEDBG mass-storage drive).
- Open the CircuitPython 11 REPL over the stock nEDBG Virtual COM Port (`115200 8N1`).
- Expose the full Curiosity Nano 48-pin edge connector (`SDA`, `SCL`, `MOSI`, `MISO`, `SCK`, `CS1–CS3`, `A0–A2`, `PWM1–PWM3`, `INT1–INT3`, `RST1–RST3`, `TX`, `RX`, `LED0`, `SW0`, `PAxx`/`PBxx`).
- Freeze [`curiosity_nano_explorer`](lib/curiosity_nano_explorer.py) straight into Flash ROM so `import curiosity_nano_explorer` works immediately out of the box with ~0 RAM overhead and **0 lines changed** between `SAM E51` and `PIC32CM JH01`.

## Live Simulated Hardware Verification

Both firmware images were booted fresh (zero files uploaded) and cross-verified across simulated `ATSAME51J20A` and `PIC32CM5164JH01048` hardware (QEMU and Renode):
- **I²C Explorer peripherals:** `MCP9808` live thermal reads, `AT24CM02` 2 Mb EEPROM R/W, and `SSD1306` 128×64 OLED framebuffer captures on both boards.
- **ADC, SPI, GPIO & FATFS on `PIC32CM JH01`:** `analogio.AnalogIn` (`board.A0` potentiometer `1.650 V → 2.970 V`, `board.A1` `2.475 V`), `SERCOM2` SPI (`MCP4821` DAC + `CS1`), `LED0`/`SW0`, and internal 64 KB `CIRCUITPY` FATFS verified across both QEMU and Renode.

| SAM E51 (`EV76S68A` · `ports/atmel-samd`) | PIC32CM JH01 (`EV29G58A` · `ports/zephyr-cp`) |
|---|---|
| ![SAM E51 live OLED capture](dist/oled_sim_capture.png) | ![PIC32CM JH01 live OLED capture](dist/oled_sim_capture_pic32cm_jh01.png) |

## Quick Start (Single-File Flash, Both Boards)

1. Seat either **SAM E51 Curiosity Nano (`EV76S68A`)** or **PIC32CM JH01 Curiosity Nano+ Touch (`EV29G58A`)** into the **Curiosity Nano Explorer (`EV58G97A`)** and plug in the Nano's nEDBG Micro-USB cable.
2. Drag and drop the matching `.hex` onto the `CURIOSITY` drive:
   - **SAM E51:** [`dist/circuitpython-same51-cnano-nedbg.hex`](dist/circuitpython-same51-cnano-nedbg.hex) *(or [`dist/circuitpython-same51-cnano-uf2.uf2`](dist/circuitpython-same51-cnano-uf2.uf2) for UF2 bootloaders)*
   - **PIC32CM JH01:** [`dist/circuitpython-pic32cm-jh01-cnano.hex`](dist/circuitpython-pic32cm-jh01-cnano.hex)
3. Open a serial terminal at **115200 8N1** on the nEDBG Virtual COM port and press any key for the REPL.
4. Run the Explorer immediately — no libraries to copy:
   ```python
   import curiosity_nano_explorer as cne
   exp = cne.CuriosityNanoExplorer()   # auto-detects board.I2C() & probes Explorer
   print(exp.probe_summary())
   exp.demo()                          # live OLED + LED row + sensor/button dashboard
   ```
   Or save [`examples/explorer_demo.py`](examples/explorer_demo.py) as `code.py` on `CIRCUITPY`.

## Built-In Curiosity Nano Explorer (`EV58G97A`) Coverage

Every Explorer peripheral from Microchip **DS50003716B** is supported in [`lib/curiosity_nano_explorer.py`](lib/curiosity_nano_explorer.py) with **zero external dependencies** (built-in 5×7 font, frozen in Flash ROM on both boards, also shipped standalone as [`dist/curiosity_nano_explorer.mpy`](dist/curiosity_nano_explorer.mpy)):

| Explorer Peripheral | Interface / Address | API | Notes |
|---|---|---|---|
| **SSD1306** 128×64 OLED | I²C `0x3D` (or `0x3C`) | `exp.oled` (`SSD1306`) | Built-in 5×7 font, `fill`, `pixel`, `hline`, `vline`, `rect`, `text`, `show` |
| **MCP23008 #1** (8× Yellow LEDs) | I²C `0x25` | `exp.set_led_row(mask)` | Active-low with `OLAT` shadow register |
| **MCP23008 #2** (Joystick + Buttons/Touch) | I²C `0x24` | `exp.read_inputs()` | 5-way joystick (`GP0–GP4`) + 3× tactile / `MTCH1030` touch buttons (`GP5–GP7`) |
| **MCP9808** Temp Sensor | I²C `0x1C` | `exp.temp_sensor.temperature_c` | Signed 13-bit, 0.0625 °C resolution |
| **VCNL4200** Proximity & ALS | I²C `0x51` | `exp.prox_sensor` | 16-bit proximity & ambient light |
| **PAC1944** Quad Power Monitor | I²C `0x10` | `exp.power_monitor.read_rails()` | Exact DS50003716B sense resistors (`51 / 0.075 / 0.050 / 0.220 Ω`) |
| **AT24CM02** 2 Mb EEPROM | I²C `0x54–0x57` | `exp.eeprom` (`read`, `write_page`) | Full 18-bit addressing across all 4 banks |
| **ATECC608B** CryptoAuthentication | I²C `0x58` | `exp.crypto.read_revision()` | Presence + `INFO` revision query |
| **MCP4821** 12-bit SPI DAC + Speaker Amp | SPI + CS | `exp.dac` (`write`, `play_tone`) | Drives Explorer Class-D speaker amp |
| **WS2812B** 8× Addressable RGB Strip | GPIO (`neopixel_write`) | `exp.neopixels` (`WS2812Strip`) | Remappable GPIO pin |
| **Discrete RGB LED** | 3× PWM / GPIO | `exp.rgb_led` (`RGBLED`) | Auto-uses `pwmio` if available, else `digitalio` |
| **Potentiometer** | ADC (`analogio`) | `exp.read_pot_volts()` | Remappable ADC pin (e.g. `board.A0`) |
| **Microphone** (`MCP6022` amp) | ADC (`analogio`) | `exp.mic.read_peak_to_peak()` | Remappable ADC pin |
| **microSD Card Slot** | SPI + CS (`sdcardio`) | `exp.mount_sd(cs_pin)` | Mounts FAT microSD at `/sd` |
| **Built-In Dashboard** | All detected I²C | `exp.demo()` / `exp.probe_summary()` | Ready-to-run Explorer demo loop |

## Verified Pinouts

### SAM E51 Curiosity Nano (`EV76S68A`, DS70005432B)
- **Console UART (nEDBG VCOM):** `SERCOM5` — `PB16` (TX) / `PB17` (RX)
- **I²C (Explorer COM):** `SERCOM2` — `PA12` (SDA) / `PA13` (SCL)
- **SPI (Explorer COM):** `SERCOM1` — `PA16` (MOSI) / `PA17` (SCK) / `PA18` (CS) / `PA19` (MISO)
- **UART / CAN1:** `SERCOM4` — `PB12` (TX) / `PB13` (RX)
- **USB Device:** `PA24` (D−) / `PA25` (D+)
- **User LED0 / SW0:** `PA14` (active-low) / `PA15` (active-low, pull-up)
- **32.768 kHz Crystal:** `PA00` / `PA01`

### PIC32CM JH01 Curiosity Nano+ Touch (`EV29G58A`, DS70005552C)
- **Console UART (nEDBG VCOM):** `SERCOM1` — `PA00` (TX) / `PA01` (RX)
- **I²C (Explorer COM):** `SERCOM0` — `PA08` (SDA) / `PA09` (SCL) (2.2 kΩ on-board pull-ups)
- **SPI (Explorer COM):** `SERCOM2` — `PA12` (MOSI) / `PA13` (SCK) / `PA15` (MISO), `PA14` (`CS1`)
- **User LED0 / SW0:** `PA19` (active-low) / `PA27` (active-low, pull-up)
- **Full 48-pin Edge Connector:** Exposed via `cnano_header` (`A0–A2`, `PWM1–PWM3`, `CS1–CS3`, `INT1–INT3`, `RST1–RST3`, `TX`/`RX`, `UART2_TX`/`RX`, `CAN_TX`/`RX`, `LIN_TX`/`RX`/`EN`, `TOUCH_BTN`/`SHIELD`, `PA00–PB23`)

## Building From Source

### SAM E51 (`ports/atmel-samd`)
Copy `board/microchip_same51_curiosity_nano/` (with `lib/curiosity_nano_explorer.py` inside its `frozen/` folder) into `circuitpython/ports/atmel-samd/boards/` and run:
```bash
cd circuitpython/ports/atmel-samd
make BOARD=microchip_same51_curiosity_nano NO_BOOTLOADER=1 -j$(nproc)
```

### PIC32CM JH01 (`ports/zephyr-cp`) + Explorer Shield
1. Copy `board/zephyr-cp/microchip_pic32cm_jh01_cnano/` into `circuitpython/ports/zephyr-cp/boards/microchip/pic32cm_jh01_cnano/` and place `lib/curiosity_nano_explorer.py` in its `frozen/` folder.
2. Copy `board/zephyr-cp/dts/bindings/microchip-curiosity-nano-header.yaml` into `circuitpython/ports/zephyr-cp/dts/bindings/`.
3. Copy `board/zephyr-cp/shields/microchip_curiosity_nano_explorer/` into `circuitpython/ports/zephyr-cp/zephyr/boards/shields/`.
4. Apply [`board/zephyr-cp/frozen_mpy.patch`](board/zephyr-cp/frozen_mpy.patch) (frozen `.mpy` ROM modules) and [`board/zephyr-cp/microchip_adc.patch`](board/zephyr-cp/microchip_adc.patch) (`microchip,adc-g1` `analogio` support).
5. Append one line to `circuitpython/ports/zephyr-cp/boards/board_aliases.cmake`:
   ```cmake
   cp_board_alias(microchip_pic32cm_jh01_cnano pic32cm_jh01_cnano)
   ```
6. Ensure `hal_microchip` is enabled in `circuitpython/ports/zephyr-cp/zephyr-config/west.yml`, run `west update`, and build:
   ```bash
   cd circuitpython/ports/zephyr-cp
   make BOARD=microchip_pic32cm_jh01_cnano SHIELD=microchip_curiosity_nano_explorer -j$(nproc)
   ```

See [`REUSE_ARCHITECTURE.md`](REUSE_ARCHITECTURE.md) for the multi-SKU reuse breakdown across `SAM`, `PIC32CM`, `PIC32CK`, and `PIC32CZ`.

## License

MIT — see [`LICENSE`](LICENSE).
