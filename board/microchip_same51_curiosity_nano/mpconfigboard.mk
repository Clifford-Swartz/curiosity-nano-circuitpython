USB_VID = 0x04D8
USB_PID = 0xE51C
USB_PRODUCT = "SAM E51 Curiosity Nano"
USB_MANUFACTURER = "Microchip Technology Inc."

CHIP_VARIANT = SAME51J20A
CHIP_FAMILY = same51

# EV76S68A has 1 MB internal flash + 256 KB SRAM and no external QSPI flash.
INTERNAL_FLASH_FILESYSTEM = 1
LONGINT_IMPL = MPZ

# Enable peripherals used on Curiosity Nano + Curiosity Nano Explorer (EV58G97A).
# (audioio/DAC, neopixel_write, displayio, i2cdisplaybus, fourwire, sdcardio are on by default for 1MB SAME51.)
CIRCUITPY_CANIO = 1

# Freeze the port-agnostic Curiosity Nano Explorer (EV58G97A) driver right into firmware so
# `import curiosity_nano_explorer` works immediately over nEDBG UART REPL with zero file copy!
FROZEN_MPY_DIRS += $(TOP)/ports/atmel-samd/boards/microchip_same51_curiosity_nano/frozen

# Optional no-bootloader mode for direct drag-and-drop flashing via nEDBG (CURIOSITY drive).
# Build with: make BOARD=microchip_same51_curiosity_nano NO_BOOTLOADER=1
ifeq ($(NO_BOOTLOADER),1)
CFLAGS += -DNO_BOOTLOADER=1
endif
