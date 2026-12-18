.. Node help page template. Copy this file to <command>.rst and replace the
   placeholders. Keep the order and headings so the editor helper and readers
   find examples and parameters consistently.

command_name
============

..  code-block:: cpp

    command_name(name[, optional_param]);

**Other names:** ``alias1``, ``alias2``

Short description of the device. State what it measures or controls and the
unit. Link related commands when useful.

Topics
------

- ``<node>/<name>``: current value and unit
- ``<node>/<name>/set``: commands accepted from MQTT

Parameters
----------

- ``name``: the name it can be addressed with via MQTT; inside code use
  ``IN(name)``.
- ``optional_param``: what it changes and its default.

Examples
--------

..  code-block:: cpp

    command_name(example, D5);

Describe what this example demonstrates.

..  code-block:: cpp

    command_name(second_example, D5, true);

Describe what this example demonstrates.

Wiring
------

- Supply voltage, pins, pull-ups, level shifting, and I2C address.

Notes
-----

- Known ranges, limitations, or related commands.

..  Rules for this format:
    - The title is the command name used in ``setup.cpp``.
    - Put each runnable example in its own ``.. code-block:: cpp`` under
      ``Examples``. Do not combine several examples in one block.
    - Document parameters in ``Parameters`` instead of inline syntax comments.
    - Put obsolete, deprecated, or legacy examples under a separate
      ``Legacy`` section, not under ``Examples``; the editor helper skips
      examples marked obsolete or legacy.
    - Add hardware details under ``Wiring`` and MQTT topics under ``Topics``.
