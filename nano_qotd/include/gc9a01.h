#pragma once

#include <Arduino.h>
#include <SPI.h>
#include "config.h"
#include "initial_screen.h"

#if defined(__AVR__)
#include <avr/pgmspace.h>
#endif

// GC9A01 Commands
#define GC9A01A_SLPIN   0x10
#define GC9A01A_SLPOUT  0x11
#define GC9A01A_DISPOFF 0x28
#define GC9A01A_DISPON  0x29
#define GC9A01A_CASET   0x2A
#define GC9A01A_RASET   0x2B
#define GC9A01A_RAMWR   0x2C
#define GC9A01A_MADCTL  0x36
#define GC9A01A_COLMOD  0x3A

// Colors (16-bit RGB565)
#define COLOR_BLACK     0x0000
#define COLOR_NAVY      0x000F
#define COLOR_DARKGREEN 0x03E0
#define COLOR_DARKCYAN  0x03EF
#define COLOR_MAROON    0x7800
#define COLOR_PURPLE    0x780F
#define COLOR_OLIVE     0x7BE0
#define COLOR_LIGHTGREY 0xC618
#define COLOR_DARKGREY  0x7BEF
#define COLOR_BLUE      0x001F
#define COLOR_GREEN     0x07E0
#define COLOR_CYAN      0x07FF
#define COLOR_RED       0xF800
#define COLOR_MAGENTA   0xF81F
#define COLOR_YELLOW    0xFFE0
#define COLOR_WHITE     0xFFFF
#define COLOR_ORANGE    0xFD20
#define COLOR_GOLD      0xFEA0

class GC9A01 {
private:
    int8_t _cs;
    int8_t _dc;
    int8_t _rst;
    int8_t _bl;

    inline void csLow() {
        digitalWrite(_cs, LOW);
    }

    inline void csHigh() {
        digitalWrite(_cs, HIGH);
    }

    inline void dcCommand() {
        digitalWrite(_dc, LOW);
    }

    inline void dcData() {
        digitalWrite(_dc, HIGH);
    }

    inline void writeSPI(uint8_t b) {
#if defined(__AVR__)
        SPDR = b;
        while (!(SPSR & _BV(SPIF)));
#else
        SPI.transfer(b);
#endif
    }

    void writeCommand(uint8_t cmd) {
        dcCommand();
        csLow();
        writeSPI(cmd);
        csHigh();
    }

    void writeData(uint8_t data) {
        dcData();
        csLow();
        writeSPI(data);
        csHigh();
    }

    void writeData16(uint16_t data) {
        dcData();
        csLow();
        writeSPI((uint8_t)(data >> 8));
        writeSPI((uint8_t)(data & 0xFF));
        csHigh();
    }

public:
    GC9A01(int8_t cs = PIN_TFT_CS, int8_t dc = PIN_TFT_DC, int8_t rst = PIN_TFT_RST, int8_t bl = PIN_TFT_BL)
        : _cs(cs), _dc(dc), _rst(rst), _bl(bl) {}

    void begin() {
        pinMode(_cs, OUTPUT);
        digitalWrite(_cs, HIGH);

        pinMode(_dc, OUTPUT);
        digitalWrite(_dc, HIGH);

        if (_bl >= 0) {
            pinMode(_bl, OUTPUT);
            digitalWrite(_bl, HIGH); // Turn backlight on
        }

        if (_rst >= 0) {
            pinMode(_rst, OUTPUT);
            digitalWrite(_rst, HIGH);
            delay(10);
            digitalWrite(_rst, LOW);
            delay(20);
            digitalWrite(_rst, HIGH);
            delay(120);
        }

        SPI.begin();
#if defined(__AVR__)
        // 8 MHz SPI clock on 16 MHz AVR (Fastest possible hardware SPI)
        SPI.setClockDivider(SPI_CLOCK_DIV2);
        SPI.setDataMode(SPI_MODE0);
        SPI.setBitOrder(MSBFIRST);
#else
        SPI.beginTransaction(SPISettings(40000000, MSBFIRST, SPI_MODE0));
#endif

        initDisplay();
    }

    // Fast SPI re-initialization on warm reset (e.g. host serial open / DTR pulse)
    // Leaves display controller and frame memory untouched: zero black screen, zero flicker
    void beginFast() {
        pinMode(_cs, OUTPUT);
        digitalWrite(_cs, HIGH);

        pinMode(_dc, OUTPUT);
        digitalWrite(_dc, HIGH);

        if (_bl >= 0) {
            pinMode(_bl, OUTPUT);
            digitalWrite(_bl, HIGH);
        }

        if (_rst >= 0) {
            pinMode(_rst, OUTPUT);
            digitalWrite(_rst, HIGH); // Hold reset inactive
        }

        SPI.begin();
#if defined(__AVR__)
        SPI.setClockDivider(SPI_CLOCK_DIV2);
        SPI.setDataMode(SPI_MODE0);
        SPI.setBitOrder(MSBFIRST);
#else
        SPI.beginTransaction(SPISettings(40000000, MSBFIRST, SPI_MODE0));
#endif
#if DISPLAY_ROTATE_180
        setRotation(2);
#else
        setRotation(0);
#endif
    }

    // Set screen rotation (0: 0°, 1: 90°, 2: 180°, 3: 270°)
    void setRotation(uint8_t r) {
        writeCommand(GC9A01A_MADCTL);
        switch (r & 3) {
            case 0:
                writeData(0x48); // MX | BGR (0 deg)
                break;
            case 1:
                writeData(0x28); // MV | BGR (90 deg)
                break;
            case 2:
                writeData(0x88); // MY | BGR (180 deg)
                break;
            case 3:
                writeData(0xE8); // MX | MY | MV | BGR (270 deg)
                break;
        }
    }

    void initDisplay() {
        // Standard GC9A01 initialization command table
        static const uint8_t PROGMEM initSeq[] = {
            0xEF, 0,
            0xEB, 1, 0x14,
            0xFE, 0,
            0xEF, 0,
            0xEB, 1, 0x14,
            0x84, 1, 0x40,
            0x85, 1, 0xFF,
            0x86, 1, 0xFF,
            0x87, 1, 0xFF,
            0x88, 1, 0x0A,
            0x89, 1, 0x21,
            0x8A, 1, 0x00,
            0x8B, 1, 0x80,
            0x8C, 1, 0x01,
            0x8D, 1, 0x01,
            0x8E, 1, 0xFF,
            0x8F, 1, 0xFF,
            0xB6, 2, 0x00, 0x00,
#if DISPLAY_ROTATE_180
            0x36, 1, 0x88, // MADCTL: MY | BGR (180 deg rotation)
#else
            0x36, 1, 0x48, // MADCTL: MX | BGR (Standard 0 deg)
#endif
            0x3A, 1, 0x05, // COLMOD: 16-bit color (RGB565)
            0x90, 4, 0x08, 0x08, 0x08, 0x08,
            0xBD, 1, 0x06,
            0xBC, 1, 0x00,
            0xFF, 3, 0x60, 0x01, 0x04,
            0xC3, 1, 0x13,
            0xC4, 1, 0x13,
            0xC9, 1, 0x22,
            0xBE, 1, 0x11,
            0xE1, 2, 0x10, 0x0E,
            0xDF, 3, 0x21, 0x0C, 0x02,
            0xF0, 6, 0x45, 0x09, 0x08, 0x08, 0x26, 0x2A,
            0xF1, 6, 0x43, 0x70, 0x72, 0x36, 0x37, 0x6F,
            0xF2, 6, 0x45, 0x09, 0x08, 0x08, 0x26, 0x2A,
            0xF3, 6, 0x43, 0x70, 0x72, 0x36, 0x37, 0x6F,
            0xED, 2, 0x1B, 0x0B,
            0xAE, 1, 0x77,
            0xCD, 1, 0x63,
            0x70, 9, 0x07, 0x07, 0x04, 0x0E, 0x0F, 0x09, 0x07, 0x08, 0x03,
            0xE8, 1, 0x34,
            0x62, 12, 0x18, 0x0D, 0x71, 0xED, 0x70, 0x70, 0x18, 0x0F, 0x71, 0xEF, 0x70, 0x70,
            0x63, 12, 0x18, 0x11, 0x71, 0xF1, 0x70, 0x70, 0x18, 0x13, 0x71, 0xF3, 0x70, 0x70,
            0x64, 7, 0x28, 0x29, 0xF1, 0x01, 0xF1, 0x00, 0x07,
            0x66, 10, 0x3C, 0x00, 0xCD, 0x67, 0x45, 0x45, 0x10, 0x00, 0x00, 0x00,
            0x67, 10, 0x00, 0x3C, 0x00, 0x00, 0x00, 0x01, 0x54, 0x10, 0x32, 0x98,
            0x74, 7, 0x10, 0x85, 0x80, 0x00, 0x00, 0x4E, 0x00,
            0x98, 2, 0x3E, 0x07,
            0x35, 0, // TEON
            0x21, 0, // INVON (Inversion On - standard for GC9A01)
            GC9A01A_SLPOUT, 0x80, // Exit Sleep + 120ms delay
            GC9A01A_DISPON, 0x80, // Display On + 120ms delay
            0x00 // End delimiter
        };

        const uint8_t *ptr = initSeq;
        uint8_t cmd;
        while ((cmd = pgm_read_byte(ptr++)) != 0x00) {
            uint8_t numArgs = pgm_read_byte(ptr++);
            bool hasDelay = (numArgs & 0x80) != 0;
            numArgs &= 0x7F;

            writeCommand(cmd);
            for (uint8_t i = 0; i < numArgs; i++) {
                writeData(pgm_read_byte(ptr++));
            }

            if (hasDelay) {
                delay(120);
            }
        }
    }

    void setAddrWindow(uint16_t x0, uint16_t y0, uint16_t x1, uint16_t y1) {
        writeCommand(GC9A01A_CASET);
        writeData16(x0);
        writeData16(x1);

        writeCommand(GC9A01A_RASET);
        writeData16(y0);
        writeData16(y1);

        writeCommand(GC9A01A_RAMWR);
    }

    // Prepare display to receive a continuous stream of pixels for full 240x240 screen
    void startPixelStream() {
        setAddrWindow(0, 0, SCREEN_WIDTH - 1, SCREEN_HEIGHT - 1);
        dcData();
        csLow();
    }

    // Write a block of raw RGB565 bytes directly over SPI
    inline void writePixelData(const uint8_t *data, uint16_t len) {
        for (uint16_t i = 0; i < len; i++) {
            writeSPI(data[i]);
        }
    }

    void endPixelStream() {
        csHigh();
    }

    void fillScreen(uint16_t color) {
        startPixelStream();
        uint8_t hi = (uint8_t)(color >> 8);
        uint8_t lo = (uint8_t)(color & 0xFF);
        for (uint32_t i = 0; i < TOTAL_PIXELS; i++) {
            writeSPI(hi);
            writeSPI(lo);
        }
        endPixelStream();
    }

    // Draw logo badge overlaid from Flash memory (PROGMEM) with exact real shape (no black border artifacts)
    void drawLogoOverlay() {
        const uint8_t *pixPtr = logo_overlay_pixels;
        for (uint8_t y = 0; y < LOGO_OVERLAY_H; y++) {
            uint8_t xStart = pgm_read_byte(&logo_row_xstart[y]);
            uint8_t spanLen = pgm_read_byte(&logo_row_len[y]);
            if (spanLen == 0) continue;

            setAddrWindow(LOGO_OVERLAY_X + xStart, LOGO_OVERLAY_Y + y,
                          LOGO_OVERLAY_X + xStart + spanLen - 1, LOGO_OVERLAY_Y + y);
            dcData();
            csLow();
            for (uint8_t x = 0; x < spanLen; x++) {
                uint8_t idx = pgm_read_byte(pixPtr++);
                uint16_t color = pgm_read_word(&logo_overlay_palette[idx]);
                writeSPI((uint8_t)(color >> 8));
                writeSPI((uint8_t)(color & 0xFF));
            }
            csHigh();
        }
    }

    // Draw initial screen: black screen, lettering at (22, 50), logo overlaid at (94, 197)
    void drawBootSplash() {
        fillScreen(COLOR_BLACK);

        // 1. Draw "Quote of the Day" lettering at (22, 50)
        setAddrWindow(INITIAL_NOLOGO_X, INITIAL_NOLOGO_Y, 
                      INITIAL_NOLOGO_X + INITIAL_NOLOGO_W - 1, 
                      INITIAL_NOLOGO_Y + INITIAL_NOLOGO_H - 1);
        dcData();
        csLow();
        const uint8_t *ptr = initial_nologo_runs;
        for (uint16_t i = 0; i < INITIAL_NOLOGO_RUNS_SIZE; i += 2) {
            uint8_t count = pgm_read_byte(ptr++);
            uint8_t colorIdx = pgm_read_byte(ptr++);
            uint16_t color = pgm_read_word(&initial_nologo_palette[colorIdx]);
            uint8_t hi = (uint8_t)(color >> 8);
            uint8_t lo = (uint8_t)(color & 0xFF);
            while (count--) {
                writeSPI(hi);
                writeSPI(lo);
            }
        }
        csHigh();

        // 2. Overlay logo at (94, 197)
        drawLogoOverlay();
    }
};
