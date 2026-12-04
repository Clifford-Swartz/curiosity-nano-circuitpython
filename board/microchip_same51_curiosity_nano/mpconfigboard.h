// This file is part of the CircuitPython project: https://circuitpython.org
//
// SPDX-FileCopyrightText: Copyright (c) 2026 Microchip / Cliff Swartz
// SPDX-License-Identifier: MIT

#pragma once

#define MICROPY_HW_BOARD_NAME "Microchip SAM E51 Curiosity Nano"
#define MICROPY_HW_MCU_NAME "same51j20"
#define CIRCUITPY_MCU_FAMILY samd51

// EV76S68A DS70005432B Section 4.2.1: Yellow LED0 on PA14, active-low.
#define MICROPY_HW_LED_STATUS (&pin_PA14)
#define MICROPY_HW_LED_STATUS_INVERTED (1)

// EV76S68A DS70005432B Section 4.2.3: 32.768 kHz crystal on PA00/PA01.
#define BOARD_HAS_CRYSTAL 1

// 256 KiB internal CIRCUITPY filesystem out of 1 MiB flash (~736 KiB for firmware).
#define CIRCUITPY_INTERNAL_FLASH_FILESYSTEM_SIZE (256 * 1024)

// Direct nEDBG flashing (no UF2 bootloader at 0x00000000) when built with NO_BOOTLOADER=1.
#ifdef NO_BOOTLOADER
#undef BOOTLOADER_SIZE
#define BOOTLOADER_SIZE (0)
#endif

// USB D-/D+ (PA24/PA25) are brought out to test points on EV76S68A.
// Keep reserved for native USB device (CIRCUITPY MSC + USB CDC).
#define IGNORE_PIN_PA24 1
#define IGNORE_PIN_PA25 1

// SWD debug lines connected to nEDBG (PA30=SWCLK, PA31=SWDIO).
#define IGNORE_PIN_PA30 1
#define IGNORE_PIN_PA31 1

// Live REPL over the Curiosity Nano's built-in nEDBG Virtual COM Port (115200 8N1)
// DS70005432B Table 4-4: PB16 = SAME51 TX (SERCOM5 PAD0), PB17 = SAME51 RX (SERCOM5 PAD1).
// Works immediately over the stock Debug Micro-USB cable with zero hardware mods!
#define CIRCUITPY_CONSOLE_UART_TX (&pin_PB16)
#define CIRCUITPY_CONSOLE_UART_RX (&pin_PB17)
#define CIRCUITPY_CONSOLE_UART_BAUDRATE (115200)

// Curiosity Nano Standard I2C (SERCOM2): PA12 = SDA, PA13 = SCL (routes to Explorer I2C bus).
#define DEFAULT_I2C_BUS_SDA (&pin_PA12)
#define DEFAULT_I2C_BUS_SCL (&pin_PA13)

// Curiosity Nano Standard SPI (SERCOM1): PA16 = MOSI, PA17 = SCK, PA19 = MISO (CS = PA18).
#define DEFAULT_SPI_BUS_MOSI (&pin_PA16)
#define DEFAULT_SPI_BUS_SCK  (&pin_PA17)
#define DEFAULT_SPI_BUS_MISO (&pin_PA19)

// Curiosity Nano Standard Edge UART (SERCOM4): PB12 = TX, PB13 = RX (routes to Explorer S501).
#define DEFAULT_UART_BUS_TX (&pin_PB12)
#define DEFAULT_UART_BUS_RX (&pin_PB13)
