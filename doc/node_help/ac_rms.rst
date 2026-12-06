ac_rms
======

..  code-block:: cpp

    ac_rms(name, mux_out, s0, s1, s2, s3)
      [.amps_per_volt(ratio)]
      [.vref(voltage)]
      [.mains_hz(hz)]
      [.channels(n)]
      [.calibration(factor)]
      ;

Create an AC RMS current-sensing device that reads up to 16 channels through a
4-bit analog multiplexer.

The driver implements a **two-pass manual RMS algorithm** over exactly one mains
cycle per channel:

1. **Pass 1** — sample the ADC for one full mains period to compute the DC bias
   (zero-crossing baseline = average of all samples).
2. **Pass 2** — sample again and accumulate ``(sample − bias)²``.  The RMS of
   these centred samples is the AC component.

The result is scaled from ADC counts to milliAmps using the CT sensor ratio,
ADC reference voltage, and an optional calibration multiplier.

Primary target hardware is the **KinCony KC868-A16** board, which uses a
16-to-1 analog multiplexer routed through GPIO 35, with select lines on
GPIOs 32, 33, 13, and 16.  The driver works on any ESP32/ESP8266 board with
a compatible multiplexer.

.. note::

   ``measure()`` blocks for approximately
   ``2 × (1 / mains_hz) × num_channels`` seconds per poll cycle.
   At 50 Hz with 16 channels that is about 640 ms.
   The default poll rate is 5 s; MQTT keepalive should not be affected
   under normal conditions.  Use ``.channels(n)`` to reduce the scan window.

MQTT interface
--------------

Each channel publishes its RMS current (in mA) to a separate subtopic:

.. code-block:: text

    <node>/<name>/0    ← channel 0 current in mA
    <node>/<name>/1    ← channel 1 current in mA
    ...
    <node>/<name>/15   ← channel 15 current in mA

Values are published only when they change (standard IoTempower behaviour).

Parameters
----------

- ``name``: device name / MQTT topic component.
- ``mux_out``: GPIO pin connected to the MUX analog output (ADC input).
- ``s0``–``s3``: GPIO pins connected to the MUX 4-bit address select lines
  (``s0`` = LSB, ``s3`` = MSB).

Modifiers
---------

``.amps_per_volt(ratio)``
    CT current-transformer scaling ratio (Amps per Volt of sensor output).
    Default: ``15.0`` A/V (matches the Kincony M16V2 CT clamp).

``.vref(voltage)``
    ADC reference voltage in Volts.  Default: ``3.3`` V (typical for ESP32/ESP8266).

``.mains_hz(hz)``
    Mains grid frequency.  Use ``50`` (Europe/Asia/Oceania, default) or ``60``
    (North/Central America, parts of Asia).

``.channels(n)``
    Number of channels to scan per measurement cycle (1–16, default 16).
    Reducing this shortens the blocking time proportionally and limits the
    number of MQTT topics published.

``.calibration(factor)``
    Global multiplicative calibration factor applied to all channel readings.
    Default: ``1.0`` (no correction).  Use values slightly above/below 1.0 to
    compensate for CT sensor tolerances.

Example
-------

Assuming the node folder is ``factory/machine-room``.

..  code-block:: cpp

    // Minimal — uses KC868-A16 default pin constants from pins.h:
    ac_rms(curr,
           KC868_MUX_OUT,
           KC868_MUX_S0, KC868_MUX_S1,
           KC868_MUX_S2, KC868_MUX_S3);

    // Full calibration for 60 Hz mains, custom CT ratio, 8 channels only:
    ac_rms(curr,
           KC868_MUX_OUT,
           KC868_MUX_S0, KC868_MUX_S1,
           KC868_MUX_S2, KC868_MUX_S3)
        .amps_per_volt(20.0)
        .mains_hz(60)
        .channels(8)
        .calibration(0.98);

Subscribe to ``factory/machine-room/curr/0`` … ``factory/machine-room/curr/7``
to read current values in mA.

Known limitations
-----------------

- ``measure()`` is blocking (busy-loops over ADC reads).  On heavily loaded
  systems, reduce ``.channels(n)`` and increase the poll rate to avoid watchdog
  resets.
- The ESP8266 ADC is 10-bit (0–1023).  The driver automatically adjusts the
  full-scale constant; update ``.vref()`` to match your ESP8266 board.
- GPIO 35, 36, 39, and 34 on ESP32 are **input-only** and cannot be used as MUX
  select lines.  Only ``mux_out`` (ADC input) should be assigned to these pins.

See also
--------

- `kc868_relay <kc868_relay.rst>`_ — 16-channel relay output for KC868-A16
- `analog <analog.rst>`_ — single-channel analog ADC reading
