# KinCony KC868-A16 Porting Audit

**Source repository:** `Minnie1st/power-measurement`
(<https://github.com/Minnie1st/power-measurement>)
**Audit date:** 2026-07-10
**Target:** IoTempower `ulno/iotempower`

---

## 1. Source Repository File Inventory

| File | Size | Classification | Rationale |
|------|------|----------------|-----------|
| `README.md` | ~1 KB | `DO_NOT_PORT` | Reference only; superseded by this doc |
| `CODE/main.cpp` | 2.9 KB | `DO_NOT_PORT` | Monolithic Arduino sketch with hardcoded credentials, buggy API call, and duplicate IoTempower infrastructure (WiFi, MQTT, reconnect logic) |
| `CODE/PowerManagement.h` | 0.7 KB | `PORT_WITH_ADAPTATION` | Class declaration for parameterized AC RMS measurement; includes unused `<TrueRMS.h>` and `<map>` headers |
| `CODE/PowerManagement.cpp` | 2.3 KB | `PORT_WITH_ADAPTATION` | 2-pass manual AC RMS algorithm is the reusable core; rewritten from scratch in IoTempower style (no license on source) |
| `CODE/README.md` | 1 B | `DO_NOT_PORT` | Empty |
| `Docs/Story.md` | ~0.5 KB | `DO_NOT_PORT` | User-story narrative, no technical content |
| `Docs/milestone.md` | ~0.5 KB | `DO_NOT_PORT` | 4-week student project timeline |
| `Docs/Power Monitoring project.pptx` | 3.2 MB | `DO_NOT_PORT` | Binary presentation slides |
| `Docs/README.md` | 1 B | `DO_NOT_PORT` | Empty |
| `Hardware/pic/IMG_0269 2.JPG` | 5.4 MB | `DO_NOT_PORT` | Binary hardware photo |
| `Hardware/pic/IMG_0270.JPG` | 3.0 MB | `DO_NOT_PORT` | Binary hardware photo |
| `Hardware/pic/IMG_0289.JPG` | 4.0 MB | `DO_NOT_PORT` | Binary hardware photo |
| `Hardware/pic/IMG_0293.JPG` | 4.4 MB | `DO_NOT_PORT` | Binary hardware photo |
| `Hardware/README.md` | 1 B | `DO_NOT_PORT` | Empty |

### 1.1 Classification Summary

| Classification | Count | Files |
|----------------|-------|-------|
| `PORT_WITH_ADAPTATION` | 2 | `CODE/PowerManagement.h`, `CODE/PowerManagement.cpp` |
| `DO_NOT_PORT` | 13 | All others |

---

## 2. Bugs Found in Source

| # | Location | Issue | Severity |
|---|----------|-------|----------|
| B1 | `CODE/main.cpp` | `getCurrentRMSManual(muxOutputPin, channel)` passes 2 args but function takes 1 → **will not compile** | Critical |
| B2 | `CODE/PowerManagement.h` | `#include <TrueRMS.h>` declared but never used | Minor |
| B3 | `CODE/PowerManagement.h` | `#include <map>` included but never used | Minor |
| B4 | `CODE/PowerManagement.cpp` `getVoltageRMSManual()` | `ADC_SCALE` defined as `4095.0f` but formula hardcodes `4096` | Minor |
| B5 | `CODE/PowerManagement.cpp` `getVoltageRMSManual()` | `VREF = 3.3f` defined but not used in the formula | Minor |
| B6 | `CODE/main.cpp` | No `delay()`/`yield()` in loop; 19 channels × 2 passes × 20 ms ≈ 760 ms blocking per iteration | Performance |

All bugs are fixed or avoided in the IoTempower implementation.

---

## 3. Licensing Assessment

The source repository has **no license file**. Under GitHub's terms of service, all rights are reserved by the author (`Minnie1st` / `minniezhou.cn@gmail.com`).

**Decision:** The 2-pass AC RMS algorithm is a well-known, widely-published measurement technique (not novel IP). The IoTempower implementation is a **clean-room rewrite** in IoTempower style, inspired by the algorithm concept but not copied line-by-line. The KC868-A16 board pin mappings are hardware facts documented in KinCony's public product materials.

No source code from `Minnie1st/power-measurement` is directly included in this integration.

---

## 4. KC868-A16 Hardware Summary

| Component | Detail |
|-----------|--------|
| MCU | ESP32-WROOM-32 |
| Relay outputs | 16 channels via two PCF8574 I2C GPIO expanders |
| Relay bank 1 (ch 1–8) | PCF8574 at I2C address `0x24` |
| Relay bank 2 (ch 9–16) | PCF8574 at I2C address `0x25` |
| Relay logic | Active-LOW (writing 0 to PCF8574 pin energises relay) |
| I2C bus | SDA = GPIO 4, SCL = GPIO 5 |
| Analog MUX output | GPIO 35 (single ADC input from 16:1 multiplexer) |
| MUX select lines | GPIO 32 (S0), 33 (S1), 13 (S2), 16 (S3) |
| Voltage ADC inputs | GPIO 36 (VP), 39 (VN), 34 |
| ADC resolution | 12-bit, 0–4095, 3.3 V reference |

---

## 5. Architecture Fit into IoTempower

### 5.1 New Board Type

`lib/node_types/kincony_a16/` is created as a minimal board type that inherits from
`esp32dev` via a `base` symlink. It overrides `src/pins.h` to expose KC868-A16 named
constants (relay I2C addresses, MUX pins, ADC pins).

### 5.2 New Device Drivers

Two new reusable device drivers are added to `lib/node_types/esp/src/`:

| Driver | Class | Purpose |
|--------|-------|---------|
| `dev_kc868_relay.h/.cpp` | `KC868_Relay_Bank` | 16-channel relay output via two PCF8574 I2C expanders |
| `dev_ac_rms.h/.cpp` | `AC_RMS` | N-channel AC current/voltage RMS via analog multiplexer |

Both drivers are **feature-gated** via `devices.ini` — they are only compiled when
the user explicitly uses the `kc868_relay` or `ac_rms` macros in their `setup.cpp`.
Existing builds are completely unaffected.

### 5.3 Driver Boundaries

```
setup.cpp
│
├── kc868_relay(relays)          → KC868_Relay_Bank (Device subclass)
│                                     │
│                               ┌──── Wire (Arduino I2C)
│                               │
│                        PCF8574 @ 0x24  → Relays 1–8
│                        PCF8574 @ 0x25  → Relays 9–16
│
└── ac_rms(curr, KC868_MUX_OUT, KC868_MUX_S0, ..., KC868_MUX_S3)
                                 → AC_RMS (Device subclass)
                                     │
                                     ├── GPIO pins (MUX control)
                                     └── analogRead() (ADC)
```

### 5.4 MQTT Topics

| Device | Topic | Description |
|--------|-------|-------------|
| `kc868_relay(relays)` | `<node>/relays` | Publishes full state: `"on off on off ..."` (16 values) |
| | `<node>/relays/set` | Commands: `"1 on"`, `"3 off"`, `"1 on 3 off"`, `"all off"` |
| `ac_rms(curr, ...)` | `<node>/curr/0` … `<node>/curr/15` | Current in mA per channel |

---

## 6. Implementation Plan

### Phase 1 – Discovery ✅
- Inspected `Minnie1st/power-measurement`
- Produced this audit report

### Phase 2 – Architecture ✅
- Defined driver interface and folder structure (see §5)

### Phase 3 – Core Support ✅
Delivered in this PR:
- KC868-A16 board type (`lib/node_types/kincony_a16/`)
- Relay bank driver (`dev_kc868_relay.h/.cpp`) with 16-channel control, state sync, error handling
- `devices.ini` + `platformio.ini` entries

### Phase 4 – Measurement ✅
Delivered in this PR:
- AC RMS driver (`dev_ac_rms.h/.cpp`) implementing the clean-room 2-pass algorithm
- Configurable: `amps_per_volt()`, `vref()`, `mains_hz()`, `calibration()`
- Per-channel subdevice MQTT publishing

### Phase 5 – Docs / Tests / Polish ✅
Delivered in this PR:
- Example node (`examples/kincony-a16/`)
- Device reference docs (`doc/node_help/kc868_relay.rst`, `doc/node_help/ac_rms.rst`)
- This audit document

---

## 7. Dependency List

| Library | Used by | Source |
|---------|---------|--------|
| `Wire` (Arduino) | `kc868_relay` | Built-in (ESP32 Arduino core) |
| `analogRead` / `micros` | `ac_rms` | Built-in (ESP32 Arduino core) |
| No additional PlatformIO libraries required | — | — |

---

## 8. Test Strategy

### 8.1 Compile Tests (CI)
- The existing `pytest -s -v test_compilation.py` infrastructure covers all devices detected in example `setup.cpp` files.
- The new example at `examples/kincony-a16/` is picked up automatically and exercises both new drivers.

### 8.2 Unit Tests (Manual or Simulation)
| Test Case | Expected Result |
|-----------|----------------|
| `set_channel(1, true)` then `get_channel(1)` | Returns `true` |
| `all_off()` then `get_channel(N)` for all N | Returns `false` |
| `all_on()` then `get_channel(N)` for all N | Returns `true` |
| MQTT `"1 on"` → relay 1 state | Channel 1 energised, PCF8574 bit 0 = 0 |
| MQTT `"all off"` | All 16 channels off, both PCF8574s write `0xFF` |
| MQTT `"1 on 3 off 9 on"` | Channels 1 and 9 on, channel 3 off |
| AC_RMS with 0V signal | Reads 0 mA (within noise floor) |
| AC_RMS `amps_per_volt(15.0)` | Scales current proportionally |
| Invalid channel `set_channel(0, true)` | Silently ignored (out of 1–16 range) |
| Invalid channel `set_channel(17, true)` | Silently ignored |

### 8.3 Hardware Smoke Checklist
- [ ] Flash `kincony-a16` example to a KC868-A16 board
- [ ] Verify node connects to WiFi and MQTT broker
- [ ] Subscribe to `<node>/relays` — confirm initial "off off..." string
- [ ] Publish `"1 on"` to `<node>/relays/set` — confirm relay 1 clicks
- [ ] Publish `"all on"` — confirm all 16 relays energise
- [ ] Publish `"all off"` — confirm all 16 relays release
- [ ] Connect a CT clamp on channel 0; verify `<node>/curr/0` publishes non-zero mA under load
- [ ] Restart node; confirm relay states start in the correct default (all off)

---

## 9. Known Limitations

1. **Blocking measurement:** `AC_RMS::measure()` blocks for approximately 2 × (1/mains_hz) × num_channels seconds per poll. At 50 Hz with 16 channels, this is ~640 ms. The default poll rate is 5 s; MQTT keepalive should not be affected under normal conditions.
2. **No state persistence:** Relay states are not written to flash. After a power cycle, all relays return to OFF regardless of previous state.
3. **Single I2C bus:** The relay driver uses the default `Wire` instance. If other I2C devices share the same bus, ensure there are no address conflicts.
4. **PCF8574 address configurable:** If your board has different PCF8574 address jumper settings, pass `addr1` and `addr2` to the constructor or use `.with_addresses(a1, a2)`.
5. **ESP32 only:** The KC868-A16 is ESP32-based; the `kc868_relay` and `ac_rms` drivers compile on any ESP32/ESP8266 board but the default pin constants in `kincony_a16/src/pins.h` are KC868-A16 specific.

---

## 10. Migration Notes

This is a new addition. There are no behaviour changes to any existing IoTempower device, board, or example. Existing users are entirely unaffected.
