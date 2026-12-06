// dev_ac_rms.cpp
// AC RMS measurement via analog multiplexer.
// See dev_ac_rms.h for full documentation.

#include "dev_ac_rms.h"

// ---------------------------------------------------------------------------
// Constructor
// ---------------------------------------------------------------------------

AC_RMS::AC_RMS(const char* name,
               uint8_t mux_out, uint8_t s0, uint8_t s1,
               uint8_t s2, uint8_t s3,
               int num_channels)
    : Device(name, 5000000), // default 5-second poll rate (5,000,000 µs)
      _mux_out(mux_out),
      _s0(s0), _s1(s1), _s2(s2), _s3(s3),
      _amps_per_volt(15.0f),
      _vref(3.3f),
      _adc_full_scale(4096),
      _mains_hz(50.0f),
      _calibration(1.0f)
{
    if (num_channels < 1) num_channels = 1;
    if (num_channels > AC_RMS_MAX_CHANNELS) num_channels = AC_RMS_MAX_CHANNELS;
    _num_channels = num_channels;

    // Create one subdevice per channel, named "0", "1", ..., "15".
    char buf[4];
    for (int i = 0; i < _num_channels; i++) {
        snprintf(buf, sizeof(buf), "%d", i);
        add_subdevice(new Subdevice(buf)); // read-only, no subscription
    }
}

// ---------------------------------------------------------------------------
// Calibration: channels()
// ---------------------------------------------------------------------------

AC_RMS& AC_RMS::channels(int n) {
    // Note: changing channel count after subdevices are created has no effect
    // on the number of MQTT topics.  This setter only affects how many channels
    // are measured in each measure() call.
    if (n < 1) n = 1;
    if (n > _num_channels) n = _num_channels; // cannot exceed constructor value
    _num_channels = n;
    return *this;
}

// ---------------------------------------------------------------------------
// Private helpers
// ---------------------------------------------------------------------------

void AC_RMS::select_channel(uint8_t ch) {
    // Drive the 4 select lines to select MUX channel `ch` (0–15).
    digitalWrite(_s0, (ch >> 0) & 0x01);
    digitalWrite(_s1, (ch >> 1) & 0x01);
    digitalWrite(_s2, (ch >> 2) & 0x01);
    digitalWrite(_s3, (ch >> 3) & 0x01);
    // Allow the MUX to settle before sampling.
    delayMicroseconds(50);
}

float AC_RMS::measure_channel_rms() {
    // Integration window = exactly one mains cycle.
    const uint32_t period_us = (uint32_t)(1000000.0f / _mains_hz);

    // ---- Pass 1: compute DC offset (average ADC reading) ----
    uint32_t vsum = 0;
    uint32_t count = 0;
    uint32_t t_start = micros();
    while ((micros() - t_start) < period_us) {
        vsum += (uint32_t)analogRead(_mux_out);
        count++;
        yield(); // allow RTOS / watchdog tasks to run
    }
    if (count == 0) return 0.0f;
    int32_t zero_point = (int32_t)(vsum / count);

    // ---- Pass 2: compute RMS of (sample − DC offset) ----
    uint64_t sum_sq = 0;
    count = 0;
    t_start = micros();
    while ((micros() - t_start) < period_us) {
        int32_t val = (int32_t)analogRead(_mux_out) - zero_point;
        sum_sq += (uint64_t)((int64_t)val * val);
        count++;
        yield();
    }
    if (count == 0) return 0.0f;

    float rms_adc = sqrtf((float)sum_sq / (float)count);

    // Convert ADC RMS → current in milliAmps:
    //   rms_adc / adc_full_scale × vref × amps_per_volt × 1000 × calibration
    float current_ma = (rms_adc / (float)_adc_full_scale)
                       * _vref
                       * _amps_per_volt
                       * 1000.0f
                       * _calibration;
    return current_ma;
}

// ---------------------------------------------------------------------------
// IoTempower lifecycle
// ---------------------------------------------------------------------------

void AC_RMS::start() {
    // Configure MUX select lines as outputs.
    pinMode(_s0, OUTPUT);
    pinMode(_s1, OUTPUT);
    pinMode(_s2, OUTPUT);
    pinMode(_s3, OUTPUT);

    // _mux_out is an ADC input – set analogReadResolution for ESP32.
#ifdef ESP32
    analogReadResolution(12); // 12-bit → 0–4095
    _adc_full_scale = 4096;
#else
    // ESP8266 has a 10-bit ADC → 0–1023
    _adc_full_scale = 1024;
#endif

    select_channel(0); // leave MUX on channel 0 by default
    _started = true;
    ulog(F("AC_RMS started: %d channel(s), mux_out=GPIO%d"), _num_channels, (int)_mux_out);
}

bool AC_RMS::measure() {
    char buf[16];
    for (int ch = 0; ch < _num_channels; ch++) {
        select_channel((uint8_t)ch);
        float ma = measure_channel_rms();
        // Format to 1 decimal place for clean MQTT payloads (e.g. "42.3")
        snprintf(buf, sizeof(buf), "%.1f", (double)ma);
        value(ch).from(buf);
    }
    return true;
}
