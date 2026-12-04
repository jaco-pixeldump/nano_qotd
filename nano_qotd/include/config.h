#pragma once
#include <Arduino.h>

// ============================================================================
// Hardware Pin Definitions for Arduino Nano
// ============================================================================
// GC9A01 Display Pinout (SPI):
// - VCC -> 5V or 3.3V (Check your module specs, most have a 3.3V LDO on board)
// - GND -> GND
// - SCL / SCK -> Pin 13 (Hardware SPI SCK)
// - SDA / DIN -> Pin 11 (Hardware SPI MOSI)
// - CS        -> Pin 10
// - DC        -> Pin 9
// - RST       -> Pin 8
// - BLK / BL  -> Pin 7 (or tie to 3.3V)
//
// Push Button:
// - Button connected between Pin 2 (D2) and GND (uses internal pull-up)
// ============================================================================

#ifndef PIN_TFT_CS
#define PIN_TFT_CS    10
#endif

#ifndef PIN_TFT_DC
#define PIN_TFT_DC    9
#endif

#ifndef PIN_TFT_RST
#define PIN_TFT_RST   8
#endif

#ifndef PIN_TFT_BL
#define PIN_TFT_BL    7
#endif

#ifndef PIN_BUTTON
#define PIN_BUTTON    2
#endif

#ifndef SERIAL_BAUD
#define SERIAL_BAUD   115200
#endif

// ============================================================================
// Display Orientation Configuration
// ============================================================================
// Set to 1 to rotate display by 180 degrees (e.g. for square/inverted PCB modules)
// Set to 0 for standard orientation
#ifndef DISPLAY_ROTATE_180
#define DISPLAY_ROTATE_180  1
#endif

// ============================================================================
// Display & Streaming Constants
// ============================================================================
#define SCREEN_WIDTH        240
#define SCREEN_HEIGHT       240
#define TOTAL_PIXELS        (57600UL)          // 240 * 240
#define TOTAL_BYTES         (115200UL)         // 57600 * 2 bytes (RGB565)

// Block size chosen for minimal RAM overhead:
// 240 bytes = 120 pixels per block.
// Nano ATmega328P has only 2048 bytes of RAM.
// A 240-byte buffer uses ~11% of RAM, safely leaving plenty for stack and UART ring buffer!
#define BLOCK_PAYLOAD_SIZE  240
#define TOTAL_BLOCKS        (TOTAL_BYTES / BLOCK_PAYLOAD_SIZE) // 480 blocks

// Protocol Framing Magic Bytes
#define SYNC_BYTE_1         0xAA
#define SYNC_BYTE_2         0x55
