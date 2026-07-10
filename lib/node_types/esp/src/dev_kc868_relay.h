// dev_kc868_relay.h
// 16-channel relay bank driver for KinCony KC868-A16
//
// Controls 16 relay outputs via two PCF8574 I2C GPIO expanders:
//   - Bank 1 (channels  1–8):  PCF8574 at addr1 (default 0x24)
//   - Bank 2 (channels 9–16): PCF8574 at addr2 (default 0x25)
//
// PCF8574 relay logic is active-LOW:
//   writing 0 to a pin energises the corresponding relay coil.
//
// MQTT interface:
//   Publish  <node>/<name>     → current state of all 16 channels,
//                                space-separated "on"/"off" values:
//                                "on off on off on off on off on off on off on off on off"
//   Subscribe <node>/<name>/set → commands (case-insensitive):
//     "N cmd"            – set channel N (1–16) to "on" or "off"
//     "N1 cmd1 N2 cmd2"  – set multiple channels in one message
//     "all on"/"all off" – set all 16 channels at once
//
// Example setup.cpp:
//   kc868_relay(relays);           // default I2C pins and addresses
//   kc868_relay(relays).with_addresses(0x20, 0x21);  // custom addresses

#ifndef _IOTEMPOWER_KC868_RELAY_H_
#define _IOTEMPOWER_KC868_RELAY_H_

#include <Arduino.h>
#include <Wire.h>
#include <device.h>

// Default PCF8574 I2C addresses used on KC868-A16
#define KC868_RELAY_ADDR1_DEFAULT 0x24
#define KC868_RELAY_ADDR2_DEFAULT 0x25

// Number of relay channels
#define KC868_RELAY_NUM_CHANNELS 16

class KC868_Relay_Bank : public Device {
private:
    uint8_t _sda;
    uint8_t _scl;
    uint8_t _addr1;    // PCF8574 for channels  1–8
    uint8_t _addr2;    // PCF8574 for channels 9–16
    // Relay state bit-masks (bit 0 = lowest channel of that bank)
    // A bit value of 0 means relay ON (active-LOW), 1 means OFF.
    // We store logical state separately for clarity.
    uint8_t _logical1; // logical state channels  1–8  (bit 0 = ch1, ... bit 7 = ch8)
    uint8_t _logical2; // logical state channels 9–16 (bit 0 = ch9, ... bit 7 = ch16)

    // Write a single byte to the PCF8574 at the given address.
    // Returns true on success.
    bool pcf8574_write(uint8_t addr, uint8_t data);

    // Push both logical states to the PCF8574 chips.
    // Returns true if both writes succeeded.
    bool sync();

    // Update the state string subdevice value from _logical1/_logical2.
    void update_state_value();

    // Parse an MQTT set-command and apply it.
    // Format: "N cmd" or "N1 cmd1 N2 cmd2 ..." or "all cmd"
    // Returns true if at least one channel was changed.
    bool parse_command(const Ustring& cmd);

public:
    // name    - device name (becomes the MQTT topic component)
    // addr1   - PCF8574 I2C address for channels  1–8  (default 0x24)
    // addr2   - PCF8574 I2C address for channels 9–16 (default 0x25)
    // sda/scl - I2C bus pins (default: board SDA/SCL from pins.h)
    KC868_Relay_Bank(const char* name,
                     uint8_t addr1 = KC868_RELAY_ADDR1_DEFAULT,
                     uint8_t addr2 = KC868_RELAY_ADDR2_DEFAULT,
                     uint8_t sda = SDA,
                     uint8_t scl = SCL);

    // --- Configuration (call before start()) ---

    // Override the I2C SDA and SCL pins.
    KC868_Relay_Bank& with_sda_scl(uint8_t sda, uint8_t scl) {
        _sda = sda;
        _scl = scl;
        return *this;
    }

    // Override both PCF8574 I2C addresses.
    KC868_Relay_Bank& with_addresses(uint8_t addr1, uint8_t addr2) {
        _addr1 = addr1;
        _addr2 = addr2;
        return *this;
    }

    // --- Runtime control ---

    // Set an individual channel (ch: 1–16, on: true=energised).
    // Returns *this for chaining.  Out-of-range channels are ignored.
    KC868_Relay_Bank& set_channel(int ch, bool on);

    // Return the current logical state of channel ch (1–16).
    // Returns false for out-of-range channels.
    bool get_channel(int ch) const;

    // Convenience: turn every relay on/off.
    KC868_Relay_Bank& all_on();
    KC868_Relay_Bank& all_off();

    // --- IoTempower device lifecycle ---
    void start() override;
    bool measure() override;
};

#endif // _IOTEMPOWER_KC868_RELAY_H_
