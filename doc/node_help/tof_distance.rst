vl53l0x / tof_distance
======================

..  code-block:: cpp

    vl53l0x(name[, long_range[, high_accuracy_slow]]);

**Other names:** ``tof_distance``

Create a new VL53L0X time-of-flight (ToF) laser distance sensor on I2C.
The measured distance is published in millimeters, clamped to 8190 mm.

Topics
------

- ``<node>/<name>``: distance in millimeters

Parameters
----------

- ``name``: the name it can be addressed with via MQTT; inside code use
  ``IN(name)``.
- ``long_range``: optional boolean, default ``false``. Enables long-range
  mode with a lower signal rate limit and longer laser pulse periods; this
  extends the range but reduces accuracy and speed.
- ``high_accuracy_slow``: optional boolean, default ``false``. Uses a 200 ms
  timing budget instead of 20 ms for more precise measurements.
- ``.with_precision(precision)``: only report changes greater than or equal
  to this value.
- ``.precision(precision)``: alias for ``with_precision()``.
- ``.filter_binarize(threshold, "high_word", "low_word")``: convert distance
  readings to binary output around a threshold.
- ``.with_filter(filter_function)``: apply a filter chain from
  `filter <filter.rst>`_.

Examples
--------

..  code-block:: cpp

    vl53l0x(distance);

Standard sensor with default settings.

..  code-block:: cpp

    vl53l0x(distance, true, false).with_precision(5);

Long-range mode with precision set to 5 mm.

..  code-block:: cpp

    vl53l0x(long_distance, true, true);

Long-range and high-accuracy modes together.

..  code-block:: cpp

    vl53l0x(proximity, false, false)
        .filter_binarize(500, "close", "far");

Proximity detector that reports ``close`` within 500 mm and ``far`` beyond it.

Wiring
------

- **VCC**: 3.3 V (2.6 to 3.5 V, recommended 3.3 V); do not connect to 5 V.
- **GND**: ground.
- **SDA**: I2C data (default hardware I2C pins, usually D2 on Wemos D1 Mini).
- **SCL**: I2C clock (default hardware I2C pins, usually D1 on Wemos D1 Mini).
- **I2C address**: 0x29 by default.
- No level shifting is required for 3.3 V ESP8266 or ESP32 boards.

Notes
-----

- Measurement range is 30 mm to 8190 mm (typical practical range about
  2000 mm).
- Interface: I2C.
- Measurement time: 20 ms by default or 200 ms in high-accuracy mode.
- Typical accuracy: ±3%, better in high-accuracy mode.
- Field of view: 27 degrees.
- The sensor compensates for ambient light and target color internally.
