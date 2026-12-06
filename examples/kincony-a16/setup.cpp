// setup.cpp — KinCony KC868-A16 example
//
// Demonstrates:
//   1. 16-channel relay bank (kc868_relay)
//   2. 16-channel AC current sensing via multiplexed ADC (ac_rms)
//
// MQTT topics published by this node (assuming the node folder is
// named "relay-panel" inside a system folder "building"):
//
//   building/relay-panel/relays          ← full state string "on off on ..."
//   building/relay-panel/relays/set      ← commands (see below)
//   building/relay-panel/curr/0          ← channel 0 current in mA
//   ...
//   building/relay-panel/curr/15         ← channel 15 current in mA
//
// Relay control commands (publish to building/relay-panel/relays/set):
//   "1 on"            – turn relay 1 on
//   "3 off"           – turn relay 3 off
//   "all off"         – turn all 16 relays off
//   "1 on 3 off 9 on" – multi-channel command
//
// Pin wiring (all defaults; see lib/node_types/kincony_a16/src/pins.h):
//   I2C SDA     → GPIO 4    (PCF8574 relay bank 1+2)
//   I2C SCL     → GPIO 5    (PCF8574 relay bank 1+2)
//   KC868_MUX_OUT  → GPIO 35  (ADC from analog MUX)
//   KC868_MUX_S0-3 → GPIO 32, 33, 13, 16

// ---- 16-channel relay bank ----
// Uses default KC868-A16 PCF8574 addresses (0x24, 0x25) and I2C pins (4, 5).
kc868_relay(relays);

// ---- 16-channel AC current sensing ----
// Reads all 16 MUX channels every 5 seconds (default poll rate).
// Calibration defaults: 15.0 A/V CT ratio, 3.3 V Vref, 50 Hz mains.
ac_rms(curr,
       KC868_MUX_OUT,
       KC868_MUX_S0, KC868_MUX_S1,
       KC868_MUX_S2, KC868_MUX_S3);

// ---- Optional: custom calibration ----
// Uncomment and adjust to match your CT sensors and mains frequency.
//
// ac_rms(curr,
//        KC868_MUX_OUT,
//        KC868_MUX_S0, KC868_MUX_S1,
//        KC868_MUX_S2, KC868_MUX_S3)
//     .amps_per_volt(15.0)   // depends on CT clamp ratio
//     .vref(3.3)
//     .mains_hz(60)          // 60 Hz for North America
//     .channels(8)           // scan only first 8 channels
//     .calibration(1.05);    // +5 % correction

// ---- Optional: react to relay state changes in code ----
// Uncomment to toggle relay 1 whenever a button on GPIO0 is pressed.
//
// input(btn, FLASHBUTTON, "up", "down")
//     .on_change([] (Device& dev) {
//         if (dev.is("down")) {
//             IN(relays).set_channel(1, !IN(relays).get_channel(1));
//         }
//         return true;
//     });
