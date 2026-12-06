// pins.h for KinCony KC868-A16
// https://www.kincony.com/how-to-code.html
//
// ESP32-WROOM-32 embedded, relay outputs via PCF8574 I2C expanders,
// 16-channel analog multiplexer for current sensing.

// --- I2C bus (shared by relay-bank PCF8574 chips) ---
// Note: on KC868-A16 the default Wire SDA/SCL are GPIO 4 and 5.
// The Arduino ESP32 core already defines SDA=21/SCL=22 as defaults;
// override here to match the KC868 hardware.
#undef SDA
#undef SCL
#define SDA 4
#define SCL 5

// --- PCF8574 I2C addresses for relay control ---
// Bank 1 (A2=1,A1=0,A0=0): relays 1–8
// Bank 2 (A2=1,A1=0,A0=1): relays 9–16
#define KC868_RELAY_ADDR1 0x24
#define KC868_RELAY_ADDR2 0x25

// --- Analog multiplexer for 16-channel current sensing ---
#define KC868_MUX_OUT 35    // ADC input from MUX output (GPIO35, input-only)
#define KC868_MUX_S0  32    // MUX select bit 0
#define KC868_MUX_S1  33    // MUX select bit 1
#define KC868_MUX_S2  13    // MUX select bit 2
#define KC868_MUX_S3  16    // MUX select bit 3

// --- Direct voltage sense ADC inputs ---
#define KC868_VOLTAGE_0 36  // GPIO36 (VP), input-only
#define KC868_VOLTAGE_1 39  // GPIO39 (VN), input-only
#define KC868_VOLTAGE_2 34  // GPIO34, input-only

// --- Onboard LED ---
// The KC868-A16 does not have a dedicated user LED on the main PCB.
// Use the ESP32 module's built-in LED (GPIO2) if present.
#ifndef ONBOARDLED
#define ONBOARDLED 2
#endif

// --- Convenience alias ---
#define FLASHBUTTON 0  // boot/flash button (GPIO0)
