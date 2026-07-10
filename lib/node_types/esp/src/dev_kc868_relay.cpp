// dev_kc868_relay.cpp
// 16-channel relay bank driver for KinCony KC868-A16
// See dev_kc868_relay.h for full documentation.

#include "dev_kc868_relay.h"

// ---------------------------------------------------------------------------
// Constructor
// ---------------------------------------------------------------------------

KC868_Relay_Bank::KC868_Relay_Bank(const char* name,
                                   uint8_t addr1, uint8_t addr2,
                                   uint8_t sda, uint8_t scl)
    : Device(name, 1000), // 1 ms poll rate to react quickly to set_channel() calls
      _sda(sda), _scl(scl),
      _addr1(addr1), _addr2(addr2),
      _logical1(0x00), _logical2(0x00) // all OFF initially
{
    // Subdevice 0: publishes full 16-channel state string.
    add_subdevice(new Subdevice()); // index 0

    // Subdevice 1 "set": subscribes to MQTT commands.
    add_subdevice(new Subdevice(str_set, true))->with_receive_cb(
        [&] (const Ustring& payload) {
            return parse_command(payload);
        }
    );

    // Initialise the state string with all "off".
    update_state_value();
}

// ---------------------------------------------------------------------------
// Private helpers
// ---------------------------------------------------------------------------

bool KC868_Relay_Bank::pcf8574_write(uint8_t addr, uint8_t data) {
    Wire.beginTransmission(addr);
    Wire.write(data);
    uint8_t err = Wire.endTransmission();
    if (err != 0) {
        ulog(F("KC868 relay: I2C write to 0x%02x failed (err=%d)"), addr, (int)err);
        return false;
    }
    return true;
}

bool KC868_Relay_Bank::sync() {
    // Active-LOW: relay ON = bit 0, relay OFF = bit 1.
    // _logical1 bit N = 1 means channel (N+1) is ON.
    uint8_t out1 = ~_logical1; // invert: logical 1 → PCF bit 0
    uint8_t out2 = ~_logical2;

    bool ok1 = pcf8574_write(_addr1, out1);
    bool ok2 = pcf8574_write(_addr2, out2);
    return ok1 && ok2;
}

void KC868_Relay_Bank::update_state_value() {
    // Build space-separated "on"/"off" string for all 16 channels.
    Ustring& v = value(0);
    v.clear();
    for (int i = 0; i < KC868_RELAY_NUM_CHANNELS; i++) {
        if (i > 0) v.add(' ');
        uint8_t logical = (i < 8) ? _logical1 : _logical2;
        int bit = i % 8;
        if ((logical >> bit) & 0x01) {
            v.add('o'); v.add('n');
        } else {
            v.add('o'); v.add('f'); v.add('f');
        }
    }
}

bool KC868_Relay_Bank::parse_command(const Ustring& cmd) {
    const char* p = cmd.as_cstr();
    if (!p || *p == '\0') return false;

    bool changed = false;

    // Tokenise: expect pairs of "channel_number state" or "all state".
    while (*p != '\0') {
        // Skip whitespace
        while (*p == ' ' || *p == '\t') p++;
        if (*p == '\0') break;

        // Read the channel token (number 1-16 or "all")
        char token[8] = {};
        int ti = 0;
        while (*p && *p != ' ' && *p != '\t' && ti < 7)
            token[ti++] = (char)tolower((unsigned char)*p++);
        token[ti] = '\0';

        // Skip whitespace between token and state
        while (*p == ' ' || *p == '\t') p++;

        // Read the state token ("on" / "off")
        char state[8] = {};
        int si = 0;
        while (*p && *p != ' ' && *p != '\t' && si < 7)
            state[si++] = (char)tolower((unsigned char)*p++);
        state[si] = '\0';

        if (state[0] == '\0') break; // malformed, stop

        bool on;
        if (strcmp(state, "on") == 0 || strcmp(state, "1") == 0) {
            on = true;
        } else if (strcmp(state, "off") == 0 || strcmp(state, "0") == 0) {
            on = false;
        } else {
            continue; // unknown state, skip this pair
        }

        if (strcmp(token, "all") == 0) {
            if (on) {
                _logical1 = 0xFF;
                _logical2 = 0xFF;
            } else {
                _logical1 = 0x00;
                _logical2 = 0x00;
            }
            changed = true;
        } else {
            int ch = atoi(token);
            if (ch >= 1 && ch <= KC868_RELAY_NUM_CHANNELS) {
                int idx = ch - 1;
                uint8_t& logical = (idx < 8) ? _logical1 : _logical2;
                int bit = idx % 8;
                if (on) {
                    logical |=  (uint8_t)(1 << bit);
                } else {
                    logical &= ~(uint8_t)(1 << bit);
                }
                changed = true;
            }
        }
    }

    if (changed) {
        if (started()) sync();
        update_state_value();
    }
    return changed;
}

// ---------------------------------------------------------------------------
// Public API
// ---------------------------------------------------------------------------

KC868_Relay_Bank& KC868_Relay_Bank::set_channel(int ch, bool on) {
    if (ch < 1 || ch > KC868_RELAY_NUM_CHANNELS) return *this;
    int idx = ch - 1;
    uint8_t& logical = (idx < 8) ? _logical1 : _logical2;
    int bit = idx % 8;
    if (on) {
        logical |=  (uint8_t)(1 << bit);
    } else {
        logical &= ~(uint8_t)(1 << bit);
    }
    if (started()) sync();
    update_state_value();
    return *this;
}

bool KC868_Relay_Bank::get_channel(int ch) const {
    if (ch < 1 || ch > KC868_RELAY_NUM_CHANNELS) return false;
    int idx = ch - 1;
    uint8_t logical = (idx < 8) ? _logical1 : _logical2;
    return (logical >> (idx % 8)) & 0x01;
}

KC868_Relay_Bank& KC868_Relay_Bank::all_on() {
    _logical1 = 0xFF;
    _logical2 = 0xFF;
    if (started()) sync();
    update_state_value();
    return *this;
}

KC868_Relay_Bank& KC868_Relay_Bank::all_off() {
    _logical1 = 0x00;
    _logical2 = 0x00;
    if (started()) sync();
    update_state_value();
    return *this;
}

// ---------------------------------------------------------------------------
// IoTempower lifecycle
// ---------------------------------------------------------------------------

void KC868_Relay_Bank::start() {
    Wire.begin(_sda, _scl);
    // Drive all relays to their current state (default: all OFF = 0xFF).
    bool ok = sync();
    if (ok) {
        _started = true;
        ulog(F("KC868 relay bank started (addr 0x%02x, 0x%02x)"), _addr1, _addr2);
    } else {
        ulog(F("KC868 relay bank: failed to reach PCF8574 – check wiring/address"));
        // We still set _started so MQTT subscription works; hardware writes will log errors.
        _started = true;
    }
}

bool KC868_Relay_Bank::measure() {
    // This is a pure output device; no measurement needed.
    // Returning true each time ensures the state string is published
    // (the Device base class suppresses duplicate publishes automatically).
    return true;
}
