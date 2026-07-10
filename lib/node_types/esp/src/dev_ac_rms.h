// dev_ac_rms.h
// AC current (and voltage) RMS measurement via an analog multiplexer.
//
// Implements a two-pass manual RMS algorithm suitable for any AC waveform:
//   Pass 1 (one mains cycle): sample the ADC to determine the DC offset
//          (zero-crossing baseline = average of all samples).
//   Pass 2 (one mains cycle): compute the RMS of (sample − DC offset).
//
// This is a clean-room implementation of the standard two-pass RMS technique.
// The algorithm concept is well-known in power-metering literature and is NOT
// derived from any specific copyrighted code.
//
// Hardware target: KinCony KC868-A16 with a 16:1 CD74HC4067-style analog MUX
// connected to ESP32 GPIO35, controlled via 4 select lines.
// Works on any ESP32/ESP8266 board with an analog multiplexer.
//
// MQTT interface:
//   Each channel publishes its RMS value to <node>/<name>/<channel_index>
//   (zero-based, e.g. <node>/curr/0 .. <node>/curr/15).
//   Values are in milliAmps (mA) by default, or Volts if used as a
//   voltage sensor (set amps_per_volt to voltage_sensitivity/1 and note units).
//
// WARNING: measure() blocks for approximately
//   2 × (1 / mains_hz) × num_channels seconds per call.
//   At 50 Hz with 16 channels that is ~640 ms.
//   Set the poll rate to at least 2000 ms to avoid MQTT keepalive issues.
//
// Example setup.cpp (KC868-A16):
//   ac_rms(curr, KC868_MUX_OUT, KC868_MUX_S0, KC868_MUX_S1,
//                KC868_MUX_S2, KC868_MUX_S3);
//
//   // Custom calibration:
//   ac_rms(curr, KC868_MUX_OUT, KC868_MUX_S0, KC868_MUX_S1,
//                KC868_MUX_S2, KC868_MUX_S3)
//       .amps_per_volt(15.0)
//       .vref(3.3)
//       .mains_hz(50)
//       .channels(16)
//       .calibration(1.05); // +5 % correction factor

#ifndef _IOTEMPOWER_AC_RMS_H_
#define _IOTEMPOWER_AC_RMS_H_

#include <Arduino.h>
#include <device.h>

// Maximum number of channels supported (limited by IOTEMPOWER_MAX_SUBDEVICES).
#define AC_RMS_MAX_CHANNELS IOTEMPOWER_MAX_SUBDEVICES

class AC_RMS : public Device {
private:
    uint8_t _mux_out;       // ADC input pin (MUX output)
    uint8_t _s0, _s1, _s2, _s3; // MUX select lines
    int     _num_channels;  // Active channels (1–AC_RMS_MAX_CHANNELS)
    float   _amps_per_volt; // CT sensor ratio (A/V)  → default 15.0
    float   _vref;          // ADC reference voltage   → default 3.3 V
    uint32_t _adc_full_scale; // ADC full-scale count   → default 4096 (12-bit)
    float   _mains_hz;      // Mains frequency (Hz)    → default 50 Hz
    float   _calibration;   // Global calibration multiplier → default 1.0

    // Select the MUX channel (0–15).
    void select_channel(uint8_t ch);

    // Measure RMS of the AC component on the currently-selected MUX channel.
    // Returns the value in mA.
    float measure_channel_rms();

public:
    // name       - device name / MQTT topic component
    // mux_out    - ADC input pin connected to MUX output
    // s0..s3     - 4 MUX select-line GPIO pins (binary address: s3=MSB, s0=LSB)
    // num_channels - number of channels to scan (1–16, default 16)
    AC_RMS(const char* name,
           uint8_t mux_out, uint8_t s0, uint8_t s1, uint8_t s2, uint8_t s3,
           int num_channels = AC_RMS_MAX_CHANNELS);

    // --- Calibration setters (call before start()) ---

    // CT current transformer ratio: Amps per Volt of sensor output.
    AC_RMS& amps_per_volt(float ratio) {
        _amps_per_volt = ratio;
        return *this;
    }

    // ADC reference voltage in Volts (usually 3.3 V on ESP32/ESP8266).
    AC_RMS& vref(float v) {
        _vref = v;
        return *this;
    }

    // Mains frequency in Hz (50 or 60).
    AC_RMS& mains_hz(float hz) {
        _mains_hz = hz;
        return *this;
    }

    // Number of channels to scan (clamped to 1–AC_RMS_MAX_CHANNELS).
    AC_RMS& channels(int n);

    // Global calibration multiplier applied to all channel readings.
    AC_RMS& calibration(float factor) {
        _calibration = factor;
        return *this;
    }

    // --- IoTempower device lifecycle ---
    void start() override;
    bool measure() override;
};

#endif // _IOTEMPOWER_AC_RMS_H_
