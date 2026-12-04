# CircuitPython 11 for Microchip Curiosity Nano + Explorer (EV58G97A)

Two working **CircuitPython 11** board ports spanning two completely different Microchip 32-bit MCU families — sharing **one zero-dependency, port-agnostic Curiosity Nano Explorer (`EV58G97A`) Python library** with **0 lines changed** between targets:

| Board | MCU | Core / Memory | CircuitPython Port | Flash Used | Free RAM (Boot) | Flashable Binary |
|---|---|---|---|---|---|---|
| **SAM E51 Curiosity Nano** (`EV76S68A`) | `ATSAME51J20A` | Cortex-M4F @ 120 MHz · 1 MB Flash / 256 KB SRAM | `ports/atmel-samd` | 565 KB / 760 KB (+ 256 KB `CIRCUITPY`) | ~246 KB | [`circuitpython-same51-cnano-nedbg.hex`](dist/circuitpython-same51-cnano-nedbg.hex) |
| **PIC32CM JH01 Curiosity Nano+ Touch** (`EV29G58A`) | `PIC32CM5164JH01048` | Cortex-M0+ @ 48 MHz · 512 KB Flash / 64 KB SRAM | `ports/zephyr-cp` | 278.7 KB / 448 KB (+ 64 KB `CIRCUITPY`) | 36.9 KB Python heap | [`circuitpython-pic32cm-jh01-cnano.hex`](dist/circuitpython-pic32cm-jh01-cnano.hex) |

Both binaries boot straight from `0x00000000` (drag-and-drop `.hex` onto the stock `CURIOSITY` nEDBG mass-storage drive), open the CircuitPython REPL over the stock nEDBG Virtual COM Port (115200 8N1), mount an internal flash `CIRCUITPY` filesystem, and drive the **Curiosity Nano Explorer (`EV58G97A`)** over standard Curiosity Nano I²C/SPI pins using the exact same [`curiosity_nano_explorer.py`](lib/curiosity_nano_explorer.py).

## Live Simulated Hardware Verification

Both firmware builds were booted and exercised end-to-end against simulated `ATSAME51J20A` and `PIC32CM5164JH01048` hardware with virtual Explorer I²C peripherals (`MCP9808` temperature sensor with live thermal injection, `AT24CM02` 2 Mb EEPROM read/write verification, and `SSD1306` 128×64 OLED framebuffer capture):

| SAM E51 (`EV76S68A` · `ports/atmel-samd`) | PIC32CM JH01 (`EV29G58A` · `ports/zephyr-cp`) |
|---|---|
| ![SAM E51 live OLED capture](dist/oled_sim_capture.png) | ![PIC32CM JH01 live OLED capture](dist/oled_sim_capture_pic32cm_jh01.png) |

## Quick Start (Hardware)

### 1. SAM E51 Curiosity Nano (`EV76S68A`)
1. Plug the board in via the nEDBG Micro-USB port.
2. Drag and drop [`dist/circuitpython-same51-cnano-nedbg.hex`](dist/circuitpython-same51-cnano-nedbg.hex) onto the `CURIOSITY` drive (no external debugger or UF2 bootloader required).
   - *(Optional: if you use an Adafruit UF2 bootloader at `0x00000000`, flash [`dist/circuitpython-same51-cnano-uf2.uf2`](dist/circuitpython-same51-cnano-uf2.uf2) instead.)*
3. Open a serial terminal at **115200 8N1** on the nEDBG Virtual COM port (`SERCOM5`, `PB16`/`PB17`) and press any key to enter the CircuitPython REPL.
4. `curiosity_nano_explorer` is already frozen into the SAM E51 firmware — run `import curiosity_nano_explorer` immediately, or copy [`examples/explorer_demo.py`](examples/explorer_demo.py) as `code.py`.

### 2. PIC32CM JH01 Curiosity Nano+ Touch (`EV29G58A`)
1. Plug the board in via the nEDBG Micro-USB port (`J18`).
2. Drag and drop [`dist/circuitpython-pic32cm-jh01-cnano.hex`](dist/circuitpython-pic32cm-jh01-cnano.hex) onto the `CURIOSITY` drive (or flash with MPLAB IPE / `pyocd`).
3. Open a serial terminal at **115200 8N1** on the nEDBG Virtual COM port (`SERCOM1`, `PA00`/`PA01`).
4. Copy the precompiled [`dist/curiosity_nano_explorer.mpy`](dist/curiosity_nano_explorer.mpy) (`6.7 KB`) to `/lib/curiosity_nano_explorer.mpy` on the internal `CIRCUITPY` flash filesystem (precompiled `.mpy` avoids on-chip AST compilation inside the 64 KB SRAM budget).
5. Run the exact same Python code:
   ```python
   import curiosity_nano_explorer as cne
   exp = cne.CuriosityNanoExplorer()
   print("I2C:", [hex(a) for a in sorted(exp.detected_i2c)])
   print("Temp:", exp.temp_sensor.temperature_c, "C")
   exp.oled.text("HELLO MICROCHIP!", 0, 0)
   exp.oled.show()
   ```

## Curiosity Nano Explorer (`EV58G97A`) Support

[`lib/curiosity_nano_explorer.py`](lib/curiosity_nano_explorer.py) has **zero external library dependencies** (includes a built-in 5×7 bitmap font) and implements drivers verified against Microchip **DS50003716B**:

| Device | Interface / Address | Driver Class | Notes |
|---|---|---|---|
| **SSD1306** 128×64 OLED | I²C `0x3D` (or `0x3C`) | `SSD1306` | Built-in 5×7 font, `pixel`, `hline`, `text`, `fill`, `show` |
| **MCP23008 #1** (8× Yellow LEDs) | I²C `0x25` | `MCP23008` | Active-low with `OLAT` shadow register |
| **MCP23008 #2** (Joystick + 3 Buttons) | I²C `0x24` | `MCP23008` | 5-way joystick (`GP0–GP4`) + 3 tactile/touch buttons (`GP5–GP7`) |
| **MCP9808** Temp Sensor | I²C `0x1C` | `MCP9808` | Signed 13-bit 0.0625 °C resolution |
| **VCNL4200** Proximity & ALS | I²C `0x51` | `VCNL4200` | 16-bit proximity & ambient light |
| **PAC1944** Quad Power Monitor | I²C `0x10` | `PAC1944` | Exact Explorer sense resistors (`51 / 0.075 / 0.050 / 0.220 Ω`) |
| **AT24CM02** 2 Mb EEPROM | I²C `0x54–0x57` | `AT24CM02` | Full 18-bit addressing across 4 banks |
| **ATECC608B** CryptoAuthentication | I²C `0x58` | `has_atecc608b` | Presence detection |
| **MCP4821** 12-bit SPI DAC | SPI + CS | `MCP4821` | Drives on-board Class-D speaker amp |
| **WS2812B** 8× RGB LED Strip | GPIO (`neopixel_write`) | `WS2812Strip` | Optional remappable GPIO pin |
| **Potentiometer** | ADC (`analogio`) | `read_pot_volts()` | Optional remappable ADC pin |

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
- **SPI (Explorer COM):** `SERCOM2` — `PA12` (MOSI) / `PA13` (SCK) / `PA15` (MISO)
- **User LED0 / SW0:** `PA19` (active-low) / `PA27` (active-low, pull-up)

## Building From Source

### SAM E51 (`ports/atmel-samd`)
Copy `board/microchip_same51_curiosity_nano/` into `circuitpython/ports/atmel-samd/boards/` and run:
```bash
cd circuitpython/ports/atmel-samd
# Direct nEDBG 0x00000000 image (no UF2 bootloader)
make BOARD=microchip_same51_curiosity_nano NO_BOOTLOADER=1 -j$(nproc)
# Or UF2 bootloader image (0x00004000)
make BOARD=microchip_same51_curiosity_nano -j$(nproc)
```

### PIC32CM JH01 (`ports/zephyr-cp`)
Zero C patches to CircuitPython or Zephyr are required:
1. Copy `board/zephyr-cp/microchip_pic32cm_jh01_cnano/` into `circuitpython/ports/zephyr-cp/boards/microchip/pic32cm_jh01_cnano/`.
2. Append one line to `circuitpython/ports/zephyr-cp/boards/board_aliases.cmake`:
   ```cmake
   cp_board_alias(microchip_pic32cm_jh01_cnano pic32cm_jh01_cnano)
   ```
3. Ensure `hal_microchip` is enabled in `circuitpython/ports/zephyr-cp/zephyr-config/west.yml` and run `west update`.
4. Build:
   ```bash
   cd circuitpython/ports/zephyr-cp
   make BOARD=microchip_pic32cm_jh01_cnano -j$(nproc)
   ```

See [`REUSE_ARCHITECTURE.md`](REUSE_ARCHITECTURE.md) for how this same `ports/zephyr-cp` blueprint scales across `PIC32CM`, `PIC32CK`, and `PIC32CZ` Curiosity Nano boards.

## License

MIT — see [`LICENSE`](LICENSE).
