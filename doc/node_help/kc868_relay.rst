kc868_relay
===========

..  code-block:: cpp

    kc868_relay(name)
      [.with_addresses(addr1, addr2)]
      [.with_sda_scl(sda_pin, scl_pin)]
      ;

Create a 16-channel relay bank device for the KinCony KC868-A16 board (and
any compatible board using two PCF8574 I2C GPIO expanders for relay output).

The device communicates with two PCF8574 I2C chips:

- **Bank 1** (channels 1–8):  PCF8574 at I2C address ``addr1`` (default ``0x24``)
- **Bank 2** (channels 9–16): PCF8574 at I2C address ``addr2`` (default ``0x25``)

The relay logic is **active-LOW**: writing a logical 0 to a PCF8574 pin
energises the relay coil (relay closed / ON).  All relays start in the OFF
state on power-up.

MQTT interface
--------------

**Publish** ``<node>/<name>``
    Full state of all 16 channels, space-separated ``on``/``off`` values::

        on off on off on off on off on off on off on off on off

**Subscribe** ``<node>/<name>/set``
    Control commands (case-insensitive):

    .. list-table::
       :widths: 40 60
       :header-rows: 1

       * - Payload
         - Effect
       * - ``"1 on"``
         - Turn relay 1 on
       * - ``"3 off"``
         - Turn relay 3 off
       * - ``"1 on 3 off 9 on"``
         - Set multiple channels in one message
       * - ``"all on"``
         - Energise all 16 relays
       * - ``"all off"``
         - Release all 16 relays

Parameters
----------

- ``name``: device name; becomes the MQTT topic component.

- ``addr1`` *(optional, default* ``0x24``\ *)*: I2C address of the PCF8574 for
  channels 1–8.

- ``addr2`` *(optional, default* ``0x25``\ *)*: I2C address of the PCF8574 for
  channels 9–16.

Modifiers
---------

``.with_addresses(addr1, addr2)``
    Override the PCF8574 I2C addresses at configuration time (call before
    ``start()``).  Useful if the address jumpers on your board differ from the
    KC868-A16 defaults.

``.with_sda_scl(sda_pin, scl_pin)``
    Override the I2C bus pins.  On the KC868-A16 the board-level ``pins.h``
    already sets ``SDA=4`` and ``SCL=5``; this modifier is for other boards.

Code API
--------

The device instance (accessed via ``IN(name)``) also exposes:

.. code-block:: cpp

    IN(relays).set_channel(ch, true);   // energise channel ch (1–16)
    IN(relays).set_channel(ch, false);  // release  channel ch
    bool on = IN(relays).get_channel(ch); // read current state
    IN(relays).all_on();                // energise all 16
    IN(relays).all_off();               // release  all 16

Example
-------

Assuming the node folder is ``building/relay-panel``.

..  code-block:: cpp

    // Default KC868-A16 addresses and I2C pins:
    kc868_relay(relays);

    // Custom PCF8574 addresses (if your board differs):
    kc868_relay(relays).with_addresses(0x20, 0x21);

Publish ``"1 on"`` to ``building/relay-panel/relays/set`` → relay 1 clicks.

Publish ``"all off"`` to ``building/relay-panel/relays/set`` → all 16 relays
release.

Known limitations
-----------------

- Relay states are **not persisted** to flash.  After a power cycle, all relays
  return to OFF regardless of their previous state.
- Uses the default ``Wire`` I2C instance.  Ensure no other device on the same
  bus has address ``0x24`` or ``0x25``.
- Compile on ESP8266 is supported but pin numbers must be appropriate for that
  platform; the ``kincony_a16`` board type is ESP32 only.

See also
--------

- `ac_rms <ac_rms.rst>`_ — 16-channel AC current sensing via analog multiplexer
- `output <output.rst>`_ — single-channel relay/GPIO output
