#include <Arduino.h>
#include "config.h"
#include "gc9a01.h"

// Instantiate GC9A01 Display Driver
GC9A01 display(PIN_TFT_CS, PIN_TFT_DC, PIN_TFT_RST, PIN_TFT_BL);

// Buffer sized strictly to comply with Nano ATmega328P spare RAM (2048 bytes total)
// 240 bytes payload = 120 pixels per block, 480 blocks total
static uint8_t rxBuffer[BLOCK_PAYLOAD_SIZE];

// Streaming State
static bool isStreaming = false;
static uint16_t expectedBlockIdx = 0;
static unsigned long lastStreamBlockTime = 0;

// Button Debounce State
static int lastButtonState = HIGH;
static unsigned long lastDebounceTime = 0;
const unsigned long DEBOUNCE_DELAY_MS = 50;

// Warm Boot Magic Flag & negotiated baud in .noinit section (preserved across hardware DTR resets)
#define WARM_BOOT_MAGIC (0x514F5444UL ^ ((uint32_t)DISPLAY_ROTATE_180 << 8))
static uint32_t warmBootMagic __attribute__((section(".noinit")));
static uint32_t activeBaud __attribute__((section(".noinit")));

static bool isSupportedBaud(uint32_t baud) {
    return (baud == 115200UL || baud == 250000UL || baud == 500000UL);
}

void handleSerialCommand(const String &cmd);
bool receiveBinaryBlock();

void setup() {
    // Initialize Push Button with internal pullup (Active LOW)
    pinMode(PIN_BUTTON, INPUT_PULLUP);

    if (warmBootMagic == WARM_BOOT_MAGIC) {
        // Warm reset (e.g. host opened/reopened serial port triggering CH340 DTR pulse).
        // Preserve both display contents and any dynamically negotiated baud rate.
        if (!isSupportedBaud(activeBaud)) {
            activeBaud = SERIAL_BAUD;
        }
        Serial.begin(activeBaud);
        display.beginFast();
    } else {
        // Cold boot (device freshly powered on)
        warmBootMagic = WARM_BOOT_MAGIC;
        activeBaud = SERIAL_BAUD;
        Serial.begin(activeBaud);
        display.begin();
        display.drawBootSplash();
    }

    // Announce ready state on serial
    Serial.println(F("NANO_QOTD:READY"));
    Serial.flush();
}

void loop() {
    // ------------------------------------------------------------------------
    // 1. Physical Push Button Handling (Triggers Quote of the Day)
    // ------------------------------------------------------------------------
    int reading = digitalRead(PIN_BUTTON);
    if (reading != lastButtonState) {
        lastDebounceTime = millis();
    }

    if ((millis() - lastDebounceTime) > DEBOUNCE_DELAY_MS) {
        static int buttonState = HIGH;
        if (reading != buttonState) {
            buttonState = reading;
            if (buttonState == LOW) {
                // Button Pressed: Fire request to Webapp Serial Bridge
                Serial.println(F("BTN:PRESS"));
            }
        }
    }
    lastButtonState = reading;

    // ------------------------------------------------------------------------
    // 2. Serial Communication Handling
    // ------------------------------------------------------------------------
    if (isStreaming && (millis() - lastStreamBlockTime > 4000)) {
        display.endPixelStream();
        isStreaming = false;
        display.drawLogoOverlay();
    }

    if (Serial.available() > 0) {
        // Peek first byte to determine if binary sync packet or ASCII command
        uint8_t firstByte = Serial.peek();

        if (firstByte == SYNC_BYTE_1) {
            // Binary Block Packet
            receiveBinaryBlock();
        } else {
            // Text Command line
            String line = Serial.readStringUntil('\n');
            line.trim();
            if (line.length() > 0) {
                handleSerialCommand(line);
            }
        }
    }
}

// Handle ASCII Text Commands
void handleSerialCommand(const String &cmd) {
    if (cmd == F("PING")) {
        Serial.println(F("PONG"));
    } 
    else if (cmd == F("START") || cmd == F("CMD:START")) {
        // Prepare display for incoming 240x240 image stream
        display.startPixelStream();
        isStreaming = true;
        expectedBlockIdx = 0;
        lastStreamBlockTime = millis();
        Serial.println(F("ACK:START"));
    } 
    else if (cmd == F("RESET") || cmd == F("CMD:RESET")) {
        if (isStreaming) {
            display.endPixelStream();
            isStreaming = false;
        }
        display.drawBootSplash();
        Serial.println(F("ACK:RESET"));
    }
    else if (cmd == F("REBOOT") || cmd == F("CMD:REBOOT")) {
        // Abort any active pixel stream and drain stale serial RX bytes
        if (isStreaming) {
            display.endPixelStream();
            isStreaming = false;
        }
        expectedBlockIdx = 0;
        while (Serial.available() > 0) {
            Serial.read();
        }

        Serial.println(F("ACK:REBOOT"));
        Serial.flush();

        // Full hardware re-initialization of GC9A01 display (RST pulse + SPI + register init)
        warmBootMagic = WARM_BOOT_MAGIC;
        display.begin();
        display.drawBootSplash();

        // Request host/webapp to re-stream the current QOTD
        Serial.println(F("QOTD:REQ_CURRENT"));
        Serial.println(F("NANO_QOTD:READY"));
        Serial.flush();
    }
    else if (cmd.startsWith(F("BAUD:"))) {
        uint32_t reqBaud = (uint32_t)cmd.substring(5).toInt();
        if (isSupportedBaud(reqBaud)) {
            if (isStreaming) {
                display.endPixelStream();
                isStreaming = false;
            }
            activeBaud = reqBaud;
            Serial.print(F("ACK:BAUD:"));
            Serial.println(activeBaud);
            Serial.flush();
            delay(25);
            Serial.end();
            Serial.begin(activeBaud);
            Serial.println(F("NANO_QOTD:READY"));
            Serial.flush();
        } else {
            Serial.println(F("ERR:BAUD"));
        }
    }
    else if (cmd == F("STATUS")) {
        Serial.print(F("STATUS:STREAMING="));
        Serial.print(isStreaming ? 1 : 0);
        Serial.print(F(",EXPECTED_BLOCK="));
        Serial.print(expectedBlockIdx);
        Serial.print(F(",BAUD="));
        Serial.println(activeBaud);
    }
}

// Receive and process a binary block
// Format:
// [0xAA] [0x55] [block_idx_H] [block_idx_L] [len_H] [len_L] [240 bytes payload] [checksum]
bool receiveBinaryBlock() {
    // Wait until at least header (6 bytes) is available
    unsigned long startWait = millis();
    while (Serial.available() < 6) {
        if (millis() - startWait > 500) {
            return false; // Timeout
        }
    }

    uint8_t b1 = Serial.read();
    uint8_t b2 = Serial.read();

    if (b1 != SYNC_BYTE_1 || b2 != SYNC_BYTE_2) {
        // Corrupted sync; flush until next sync or empty
        return false;
    }

    uint8_t idxH = Serial.read();
    uint8_t idxL = Serial.read();
    uint16_t blockIdx = ((uint16_t)idxH << 8) | idxL;

    uint8_t lenH = Serial.read();
    uint8_t lenL = Serial.read();
    uint16_t len = ((uint16_t)lenH << 8) | lenL;

    if (len > BLOCK_PAYLOAD_SIZE) {
        Serial.print(F("NACK:"));
        Serial.println(blockIdx);
        return false;
    }

    // Read payload bytes
    uint16_t bytesRead = 0;
    startWait = millis();
    while (bytesRead < len) {
        if (Serial.available() > 0) {
            rxBuffer[bytesRead++] = Serial.read();
        } else if (millis() - startWait > 500) {
            // Payload timeout
            Serial.print(F("NACK:"));
            Serial.println(blockIdx);
            return false;
        }
    }

    // Read 1-byte checksum (sum of payload bytes)
    startWait = millis();
    while (Serial.available() < 1) {
        if (millis() - startWait > 200) {
            Serial.print(F("NACK:"));
            Serial.println(blockIdx);
            return false;
        }
    }
    uint8_t expectedChecksum = Serial.read();

    // Verify Checksum
    uint8_t actualChecksum = 0;
    for (uint16_t i = 0; i < len; i++) {
        actualChecksum += rxBuffer[i];
    }

    if (actualChecksum != expectedChecksum) {
        Serial.print(F("NACK:"));
        Serial.println(blockIdx);
        return false;
    }

    // If display stream was not opened yet, open it now
    if (!isStreaming) {
        display.startPixelStream();
        isStreaming = true;
    }

    // Write chunk directly to GC9A01 via SPI
    display.writePixelData(rxBuffer, len);

    expectedBlockIdx = blockIdx + 1;
    lastStreamBlockTime = millis();

    // Send ACK to trigger next block transmission from Webapp
    Serial.print(F("ACK:"));
    Serial.println(blockIdx);

    // If final block has arrived
    if (blockIdx >= (TOTAL_BLOCKS - 1)) {
        display.endPixelStream();
        isStreaming = false;
        // Overlay logo badge from Flash memory on top of rendered quote
        display.drawLogoOverlay();
        Serial.println(F("DONE"));
    }

    return true;
}
