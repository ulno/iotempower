# TODO

Next actions for the repository. One item, one owner, one acceptance check.
Design rationale lives in `doc/architecture-decisions.rst`; this file does not
repeat it.

Priority: **P0** breaks a common build or a documented promise. **P1** open
upstream bug. **P2** recently merged work that needs a follow-up. **P3**
cleanup and documentation.

Upstream issues were reviewed on 2026-12-13. Items labeled duplicate are
skipped; the rest of the open bug reports are below.

## Semester preparation (2027 courses)

Next semester uses IoTempower in Microcontroller Programming and in IT
Security and Safety and Security. Rank by course risk: broken builds and
fresh-install failures first, then secure communication and classroom
operation, then features.

### New course TODOs

- [ ] **Freeze the semester baseline and support matrix.** Pick the exact
      course boards, OS versions (Linux, Windows 11 WSL, Windows native USB),
      gateway platform, PlatformIO/library pins, and tested commit. Done when
      a clean machine installs, compiles, deploys, and publishes MQTT using
      only the documented path.
- [ ] **Fresh-install matrix and offline cache.** Validate Linux, Windows 11
      WSL, Windows native USB, macOS if supported, and the gateway image on
      clean machines. Cache PlatformIO packages/libraries and Python wheels
      for classroom or offline use; document recovery.
- [ ] **Add an `iot doctor` preflight command.** Check PlatformIO, Python
      packages, serial ports and permissions, download cache, disk space,
      WiFi/MQTT reachability, firewall/OTA port, time sync, and `system.conf`.
      Give actionable errors.
- [ ] **Classroom gateway image, backups, and reset.** Preconfigured gateway
      with MQTT, web menu, services, backups, one-command reset and restore,
      and spare SD cards.
- [ ] **Per-team isolation.** Broker users/ports or topic namespaces,
      isolated SSID/VLAN or local routers, static leases, no client isolation,
      2.4 GHz, and a fallback when campus networking blocks multicast or
      client-to-client traffic.
- [ ] **Course kit manifest and preflight lab.** Exact boards, sensors,
      cables, power supplies, spares, and known-good pinouts; one minimal
      example per board. Keep the board set small.
- [ ] **Verify `doc/testing.rst` against the scripts.** Check every `iot
      test` shortcut, board/device list, Docker path, and hardware
      prerequisite; add expected output and failure explanations.
- [ ] **Security baseline and threat model.** Document trust boundaries,
      MQTT auth/ACL/TLS, device identity, certificate provisioning/rotation,
      adoption trust, OTA key/signing, credential storage in `system.conf` and
      Windows exports, secret rotation, and audit/logging. State what is not
      protected.
- [ ] **Harden the default broker.** Decide whether anonymous access is
      allowed, add per-team/per-node credentials and ACLs, document TLS and
      client certificates, and test wrong CA, expired cert, wrong password,
      and unauthorized topic access.
- [ ] **Security lab fixtures and guardrails.** Isolated exercise networks,
      reset scripts, packet/log capture points, sniffing/rogue-node/MITM/
      replay/tampered-firmware exercises, and an ethics/lab-boundary note:
      test only the provided network.
- [ ] **Safety behavior for outputs and power loss.** Define safe
      actuator/output states on boot, network loss, and config error; watchdog
      reset reporting; brownout handling; OTA rollback or recovery after power
      loss during an update. Add tests.
- [ ] **Security regression tests.** Automate TLS success/failure, CA and
      hostname validation, ACL enforcement, OTA signature/tamper rejection,
      unauthorized adoption, and a secret scan of examples and exported
      builds.

### Ranked order

**Rank 0 - fix first, before course material is final:**
1. P0 compilation failures, #241 analog filter/precision crash, and #71
   default `system.conf`.
2. Choose the course kit/hardware matrix; fix only those boards and devices
   and set the compile profile.
3. P1 secure communication review, broker hardening, and the threat model.
4. Verified quickstart, first-node, adoption/dongle, testing, TLS, and
   hardware docs; retire remaining CloudCmd mentions.

**Rank 1 - finish before teaching starts:**
5. Fresh-install matrix, `iot doctor`, `deploy_serial.bat` default, test
   `deploy.bat`/`flash.bat`, and WSL `.bat` forwarding; evaluate native
   Windows only if WSL remains unreliable.
6. Minimal hardware testbed, native C++ tests, and security regression tests.
7. M5/display/adoption/unified library work only if M5 is in the kit;
   otherwise defer.
8. Safety behavior, classroom gateway image, per-team isolation, kit manifest,
   and spares.
9. Course examples, troubleshooting guide, and verified testing docs.

**Rank 2 - during semester or as course projects:**
10. Signed reverse/pull OTA (fits the security course and solves firewall and
    sleeping-device issues).
11. QEMU OpenCores Ethernet and virtual devices.
12. Serial MQTT bridge, ESP-NOW gateway, UI/widget/color/pixel/LED matrix,
    remaining M5 and I2S docs.
13. Textual menu cleanup and remaining P3 items that block teaching.

**Rank 3 - after semester:**
14. Native Windows/Python/uv rewrite, Termux cleanup, broad UI library,
    Wokwi experiments, and large refactors.

## P0: failing compilation tests

Found in a `tests/test_compilation.py` run on 2026-12-16 for `m5core_basic`,
`m5core_fire`, `m5stickc_plus2`, `m5sticks3`, `m5nanoc6`, `m5atoms3_lite`,
and `esp32_c6_devkitm_1` (196 passed, 18 failed). None of them comes from the
M5 boards.

- [ ] **`gmp343` does not compile on ESP32.** `toolbox.h` redefines `F(x)`
      as plain `x` on ESP32, so `send_command(F("SEND"))` in
      `dev_gmp343.cpp` passes a `const char*` to a
      `const __FlashStringHelper*` parameter. Change `send_command()` to
      take `const char*` (or add an overload). Done when `gmp343` compiles on
      all seven boards.
- [ ] **`rgb_strip` does not compile on ESP32.** Fails on all seven boards;
      the error was not analyzed. `devices.ini` marks the FastLED variant as
      deprecated in favor of `rgb_strip_bus`. Fix it or drop it from
      `tests/conf_data.py` and the docs.
- [ ] **`servo` and `melody` do not compile on ESP32-C6.** ESP32Servo
      (`ESP32PWM.cpp`) uses `ledcSetup`, `ledcAttachPin`, and `ledcDetachPin`,
      which arduino-esp32 core 3 (pioarduino) removed. `melody` depends on
      `pwm` and therefore on ESP32Servo. Update ESP32Servo to a core 3
      release or use the new LEDC API on pioarduino boards. Done when both
      compile on `m5nanoc6` and `esp32_c6_devkitm_1`.

## P1: secure communication (urgent)

- [ ] **Reevaluate encryption/TLS code and open security PRs on master.**
      Audit the existing `MQTT_USE_TLS` implementation
      (`doc/mqtt-with-tls.rst`, `lib/node_types/esp/src/main.cpp`, broker
      scripts `bin/mqtt_*`, `bin/mqtt_generate_certificates`) and the
      advertised encryption/libhydrogen work, plus all open PRs on master
      touching TLS, encryption, certificates, credentials, adoption, and
      OTA keys. Decide what is supported and tested for:
      - encrypted and authenticated communication inside an IoTempower
        network (local broker, node-to-node paths, and payload encryption if
        kept),
      - cloud-based MQTT over TLS from devices (CA and hostname validation,
        client certificates, certificate provisioning and rotation, memory
        limits on ESP8266 and ESP32).
      Record a threat model, defaults, provisioning/rotation flow, and test
      matrix; merge, close, or defer each PR explicitly. Done when local and
      cloud TLS MQTT have a tested, documented path and the FAQ/TLS docs
      match the code. Related: ADR-003.

## P1: open upstream bugs

- [ ] **#241 analog filter and precision crash.** `.filter_time_average` and
      `.with_precision()` crash the controller on an analog input.
      [#241](https://github.com/iotempire/iotempower/issues/241).
      Reproduce on ESP32 and ESP8266, then fix in the filter chain or in
      `dev_input_analog`.
- [ ] **#40 infrared driver stopped working.** No label, but reported as a
      regression. [#40](https://github.com/iotempire/iotempower/issues/40).
      Check the IR receiver against the current core; see
      `lib/node_types/esp/src/dev_ir_receiver.*`.
- [ ] **#17 adoption mode error on PowerShell.** Reproduce the screenshot
      case. [#17](https://github.com/iotempire/iotempower/issues/17).
- [ ] **#71 no default `system.conf` in `iot-systems`.** The installer
      should copy a default.
      [#71](https://github.com/iotempire/iotempower/issues/71).
- [ ] **#105 Termux install cleanup.** glibc and compilation on a phone.
      [#105](https://github.com/iotempire/iotempower/issues/105).
      Lower priority unless a course depends on Termux.

## P2: reverse (pull) OTA updates

- [ ] **Let devices pull signed firmware updates instead of receiving push
      OTA.** Add a device-side update check over MQTT or a specific HTTP
      endpoint, verify a signed manifest/firmware and version, then apply
      it. This lets sleeping devices update on wake and removes the inbound
      firewall/port-forwarding problems for Windows and other hosts. Define
      update manifest and delivery (MQTT payload limits vs HTTP download,
      TLS), signature and anti-rollback checks, per-node targeting,
      retry/rollback, and how nodes report installed versions. Keep push
      OTA as fallback until proven. Lower priority than secure communication.

## P2: M5StickS3 follow-ups from the merge review

- [ ] **Add a real microphone recording device.** The
      `examples/m5sticks3/microphone-level` example polls `M5.Mic` directly
      and is only a display demo. It now carries a warning and a TODO.
      Add a recording/streaming API (or extend `m5stickc_mic`), then rewrite
      the example on top of it.
      File: `examples/m5sticks3/microphone-level/setup.cpp`.
- [ ] **Verify the M5StickS3 speaker and microphone share the audio codec
      cleanly.** The example calls `M5.Speaker.end()` before recording and
      `M5.Speaker.setVolume()` in `start()`. Document the required order in
      the project page.
- [ ] **Add a hardware photo and pin table for the new boards.** The pin
      definitions are in `lib/node_types/<board>/src/pins.h`; the docs should
      show the Grove, HAT, IR, and button pins.

## P2: Windows deploy follow-ups

First evaluate how much work is left for a native Windows IoTempower
(no WSL), ignoring optional midnight commander (`mc`) support and deferring
the other items below. A rewrite of most bash scripts to Python is a
candidate step to consider before committing to either a native Windows
port or a Windows test rig.

### Inspection report 1: Bash orchestration to Python and uv

Scope: move essentially all orchestration to Python; keep the firmware C++
and PlatformIO build untouched. Assume one experienced developer with an
AI-assisted stack: DeepSeek V4.1 Flash for bulk edits and analysis, local
Qwen 4 35B for cheap/offline loops, Claude Code for larger cross-file
changes, and Brave/Tavily search access. Estimates are focused integration
days, not raw typing days; each feature should land in a few days or less.
Existing Linux/macOS/Termux behavior is preserved, and small OS-specific
shell calls are allowed behind Python adapters if cheaper than a rewrite.

Inventory (2026-12-18): ~111 entries in `bin/`; about 150 shell scripts and
~7.2k shell lines (about 6.8k in `bin/`, about 0.9k in platform installers
plus `run` and `lib/shell_starter`). Already Python: about 3.2k lines across
the Textual menu, `ap_configurator`, dongle tools, `command_checker.py`, and
`docserver.py`, plus a pytest suite. Many scripts are thin wrappers around
`tmux` (45 references), `systemctl`, `caddy` (14 files), node/npm (52 files),
and per-OS package managers (35 files).

| Work item | Estimate |
|---|---|
| Package/CLI skeleton, config and env model, `iot`/`run`/`shebang_run` replacement | 1-2 dev days |
| Core build/deploy/compile/serial/OTA/adopt/WiFi-export paths (~12 scripts) | 2-3 dev days |
| Services wrappers: MQTT, Caddy, menu, Node-RED, tmux/process control (~20 scripts) | 1-2 dev days |
| Installer, per-OS package adapters, virtualenv -> `uv` migration and lockfiles | 1-2 dev days |
| WiFi/AP/OpenWrt/access-point wrappers | 1-1.5 dev days |
| Tests, CI, mocks, docs, dual-run transition and cleanup | 1-2 dev days |
| **Total** | **7-12 dev days (1.5-2.5 weeks)** |

MVP for `uv` plus Python on a Linux host (config, compile/deploy, serial/OTA,
Windows export, installer/core requirements) is about 2-4 focused dev days.

Main risks: shell-sourced environment variables and `PATH` are used by every
script, so the Python config model must be defined first; `uv` must replace
`python -m venv`/`pip` in `iot_install`, `iot_upgrade`, and the shell starter;
many wrappers depend on Linux services or tmux and need explicit capability
checks instead of pretending to be portable; tests and docs must move with
the CLI. Do not rewrite OS package managers beyond `subprocess` calls.

### Inspection report 2: Native Windows 11 after the Python conversion

Assumption: report 1 is done, `uv` installs Python dependencies, native
PlatformIO runs (already known to work well on Windows), and the same
AI-assisted stack is available. Git Bash may be present but should not be
required for the core path. Access point and Linux gateway services are out
of scope for the first native version.

| Work item | Estimate |
|---|---|
| `uv`-managed Python, entry points and small `.cmd`/PowerShell shims; no shell sourcing | 0.5-1 dev day |
| Replace symlink-based build tree in `prepare_build_dir` with copy/junction handling; Windows paths and CRLF | 1-2 dev days |
| COM-port discovery, PlatformIO serial upload, `console_serial`, esptool/dongle paths | 1-2 dev days |
| `deploy`/OTA port using `espota.py` and MQTT IP lookup (already proven by `deploy.bat`) | 0.5-1 dev day |
| Process/service management without `tmux`/`systemd`: MQTT, Caddy, browser menu, Node-RED | 2-3 dev days |
| Windows installer/bootstrap (uv, PlatformIO, optional Node-RED, PATH, shortcuts) | 1-2 dev days |
| Menus/TUI, editor detection, shell escape and terminal behavior | 0.5-1 dev day |
| Tests with mocks plus GitHub Actions `windows-latest` and one real Windows 11 laptop | 1-2 dev days |
| **Core MVP total** (compile, serial, OTA, config, export, menu basics, uv install) | **4-7 dev days (about 1-1.5 weeks)** |
| **Full non-AP total** (with MQTT/web/menu/Node-RED services) | **8-13 dev days (about 2-3 weeks)** |

Biggest risks: the build-tree symlinks (needs a tested copy or junction
strategy and care with PlatformIO cache), Windows path quoting and process
spawning, COM port reset behavior, UAC elevation for firewall rules, and
replacing `tmux`/`systemd` service lifecycles. Access point, WiFi routing,
OpenWrt and Termux/macOS installer parity should remain Linux/macOS-only or
be deferred.

Recommendation: the Python/`uv` conversion makes a native Windows 11 version
realistic, and with the AI-assisted stack a core MVP is a short multi-day
sprint, clearly cheaper than building and debugging a nested Windows test
rig. Do the Python conversion first, keep POSIX-only features behind
capability checks, validate Windows with GitHub Actions plus one real laptop,
and keep WSL as an alternate until the native path passes the same deploy
tests. Elapsed calendar time may still be longer for hardware, UAC, driver,
and one-real-laptop validation waiting periods.

- [ ] **Verify `flash.bat` on Windows and make it the default.**
      `deploy windows` now exports `deploy_serial.bat` (PlatformIO compile and
      upload) as the default for initial flashing. `flash.bat` (esptool on the
      prebuilt images) is experimental and untested. Test it on a clean Windows
      machine for ESP32 and ESP8266, verify the bundled intelhex fallback and
      image offsets, then switch the docs/README defaults to `flash.bat`.
- [ ] **Test `deploy.bat` as the Windows network deploy workaround.**
      The exported `deploy.bat` runs `espota.py` from Windows instead of WSL.
      Verify preconfigured/argument node IP, `key.txt`, `--port=8266` and
      `--host_port`, the Windows firewall rule, and retry behavior. Document it
      as the workaround when WSL NAT or mirrored networking fails.
- [ ] **Allow running the exported Windows `.bat` files from WSL.** If
      `deploy_serial.bat`, `deploy.bat`, or `flash.bat` is called from inside
      WSL (for example from the node folder or exported folder), detect WSL and
      forward the call to Windows via `cmd.exe /c` by default, or at least
      provide a permanent opt-in/wrapper option. Verify it works from both the
      exported folder and the node directory, with arguments (port/IP) passed
      through and output shown in the WSL terminal.
- [ ] **Evaluate Windows-native IoTempower instead of WSL-only testing.**
      PlatformIO already runs well natively on Windows. Compare two paths:
      (1) build a Windows-test rig on Linux (WinBoat or a QEMU/KVM Windows 11
      VM with nested virtualization for WSL2) to validate the `.bat` files, or
      (2) rewrite/adapt IoTempower to run fully on Windows with Git Bash plus a
      local Python managed by `uv` (and native PlatformIO), removing the WSL
      dependency. Estimate porting effort, which scripts/bin tools are
      POSIX-only, and whether native Windows becomes the simpler long-term
      path for the course.
- [ ] **Revisit WSL mirrored networking failures.** Mirrored networking left
      WSL without network access on student Windows 11 laptops in course
      tests. Keep the warning and the NAT portproxy/`deploy.bat` fallbacks;
      retest with newer Windows/WSL builds before offering it again.

## P2: sensor follow-ups

- [ ] **Verify the waterproof SR04-M2 on the 5V Atom S3 test board
      (parked 2026-12-18).** The plain HC-SR04 works with the updated
      driver; the SR04-M2 still gets no echo on Atom S3 (G5=TRIG/RX,
      G6=ECHO/TX through the 1k/2k divider, 5V supply). Diagnostics now log
      `echo=... started=...` on timeout and support `.with_trigger_pulse_us()`,
      `.with_trigger_active_low()`, `.with_timeout_us()`, and
      `.with_interval_ms()`. Next: test a second module or separate clean 5V
      supply with common GND, check the module RX idle level (active-low
      clone?), ECHO pull-up (4.7k-10k to VCC), ECHO high level at the GPIO,
      module mode/pot (not UART or low-power mode), and a hard target at
      ~1m. Files: `lib/node_types/esp/src/dev_distance_hcsr04.*`,
      `doc/node_help/hcsr04.rst`.

## P2: Fresh editor and clangd LSP evaluation

Evaluate making Fresh the default terminal editor for the system management flow
and generating clangd context for `setup.cpp`. Fresh has native LSP support with
built-in C/C++ clangd setup (diagnostics, completion, hover, go-to-definition,
code actions), runs on Linux/macOS/Windows, and already sits first in the
`iot_edit` fallback order after `$EDITOR`; the installer does not install it
yet.

The main technical gap is that `setup.cpp` is a fragment included through the
generated `build/src/setup.h`, and device macros come from generated
`devices_generated.h` (`command_checker.py`). Without generated clangd metadata
the editor will report unknown device macros and missing includes. The flow
needs generated `compile_flags.txt` or `compile_commands.json` / `.clangd`
config in the node/build context and the correct working directory.

Fresh plugins are TypeScript programs running in a sandboxed QuickJS/Deno
environment. The plugin API exposes `registerCommand`, command palette and
keybindings, buffer/path inspection, `insertAtCursor`/`insertText`, prompts or
pickers, and `spawnHostProcess`. A small IoTempower plugin or bundle can
therefore offer file-type-aware commands like the internal editor helpers.
Keep one source of truth: have the plugin call a small helper command backed by
`editor_helpers.py` (for command examples and boards) or consume generated
JSON, rather than duplicating the docs and `platformio.ini` parsers in
TypeScript.

- [ ] **Prototype Fresh + clangd on a node.** Install Fresh and clangd on a
      test host, generate a compile database or `.clangd` config from the
      prepared build tree, and verify diagnostics, completion, hover, and
      go-to-definition for device macros and `IN(...)` in `setup.cpp`. Check
      Linux, Windows/WSL, and macOS.
- [ ] **Decide installer and default policy.** Evaluate installing Fresh and
      clangd as optional convenience/LSP components in `iot_install`, making
      `iot_edit` prefer Fresh when available, and whether the menu External
      flow should open Fresh by default. Estimate package size, Windows and WSL
      support, and Termux fallback.
- [ ] **Replace internal-editor helpers before retiring it.** The internal
      editor currently provides command/example insertion, board picker,
      system.conf generator routing, and web/browser fallback. Prove equivalent
      flows with a Fresh plugin/bundle, snippets/templates, generated
      `node.conf`, and menu actions, or keep the internal editor for
      browser/no-LSP environments.
- [ ] **Prototype an IoTempower Fresh plugin** (~1-2 days). Register
      "IoTempower: Insert command example" for `setup.cpp` and
      "IoTempower: Choose board" for `node.conf`; verify buffer-path detection,
      insertion, prompt/picker behavior, and `spawnHostProcess`/filesystem
      access in the sandbox. For `system.conf`, route to the generator or menu
      flow. Confirm the same works from a packaged bundle and on Linux,
      Windows/WSL, and macOS.
- [ ] **Decide whether to retire the internal editor.** Retire only if Fresh +
      LSP is proven better for students on supported terminals and the browser
      menu still has a fallback. Rough effort: prototype and build metadata
      1-2 days; installer/flows 1-2 days; cross-platform check 1 day.

## P2: Dongle, adoption, and displays on M5Stack

- [ ] **Dongle and adoption on M5Stack built-in screens.** Make
      `lib/esp_dongle` and the adoption flow work on M5Stack boards (Core
      Basic/Fire, StickC/Plus/Plus2, StickS3, Atom S3, and other supported
      models) both as a dongle and as a client waiting to be adopted. Show
      all adoption information on the built-in display: WiFi/AP name, IP,
      MQTT server, node name/topic, adoption status and instructions, and
      errors. Initialize the display before WiFi/adoption and keep the serial
      console and headless path unchanged.
- [ ] **Make the I2C OLED screen support generic.** The normal I2C OLED
      display path is currently embedded and only default/tested on specific
      platforms such as the Wemos D1 mini. Extract it into a platform-neutral
      display abstraction and configuration, handle SDA/SCL pins and I2C
      address per board, and test it across the supported ESP boards. Document
      supported displays and wiring.
- [ ] **Add color and pixel support to text displays and evaluate a shared
      UI/widget layer.** Text displays currently expose text only. Add basic
      color and pixel/coordinate primitives where the underlying display
      supports them, then evaluate merging a common UI/widget library that
      extends across text displays (I2C OLED, M5 LCD/OLED) and LED matrices
      and strips. Keep `setup.cpp` devices and MQTT commands consistent
      across targets and avoid one-off drawing code in each driver.
- [ ] **Add a bridge hook to the dongle/adoption flow.** Keep the
      dongle/adoption protocol transport-independent and leave an explicit
      hook for a bridge. Evaluate options before choosing: ESP-NOW bridge,
      a cheap low-client-count WiFi network, ESP-MESH, ESP-NOW mesh, or
      Martin Ger's WiFi repeater stack in between. This links to the
      follow-up transports section; do not commit to one backend yet.

## P2: M5Stack Core follow-ups

- [ ] **Unify device library usage across boards, including M5Stack.**
      Built-in IMU, buttons, I2S audio devices, and screens currently have
      board-specific paths or separate M5Unified/M5GFX wrappers beside the
      generic device implementations. Provide one device abstraction per
      peripheral family so the same `setup.cpp` devices work on M5Stack and
      generic boards, selecting the correct library per board (M5Unified,
      M5GFX, and the generic IMU/I2S/display libraries) without duplicate
      drivers. Cover built-in IMU, buttons, I2S devices, and displays, and
      verify with the compile matrix plus hardware checks.
- [ ] **Support the M5Stack Fire microphone.** The analog mic on GPIO 34
      works with `analogRead()`, but `M5.Mic` in ADC mode (M5Unified 0.2.29
      and 0.3.1, arduino core 2.0.17) returns a constant value and blocks for
      200 - 1000 ms per recording, also in a plain sketch without WiFi.
      Report it upstream to M5Unified or add a small ADC sampling driver.
      Done when `m5stickc_mic` streams audio on `m5core_fire`.
      Notes: `lib/node_types/m5core_fire/src/pins.h`.

## P3: documentation and cleanup

- [ ] **Migrate all reStructuredText to Markdown.** Convert `doc/**/*.rst`,
      `examples/**/README.rst`, and the documentation tooling (`doc/conf.py`,
      Makefile, link targets, man-page generation) to Markdown, for example
      MkDocs or MyST. Keep anchors, command links, code blocks, and the
      `node_help` example parser working; update template, build commands,
      CI, and `AGENTS.md` in the same change.
- [ ] **Migrate `doc/node_help/` pages to `TEMPLATE.rst`.** Normalize pages
      when touched: command title, Syntax block, description, Topics,
      Parameters, one example per cpp code-block under Examples, Wiring and
      Notes; move obsolete or legacy examples to a Legacy section. Done when
      the editor helper picks up every example cleanly.
- [ ] **Finish the I2S audio docs.** The new pages cover syntax, topics, and
      commands. Add wiring photos and a WAV format note (sample rate, bit
      depth, channels).
- [ ] **Check the MQTT TLS example against the current broker config.** The
      guide is from May 2026; verify ports, certificate paths, and node
      flags before the next course run.
- [ ] **Retire the remaining CloudCmd mentions.** The Caddy proxy now serves
      the browser menu at `/menu/` instead of CloudCmd. Update the pages that
      still present CloudCmd as the web file manager (`quickstart.rst`,
      `installation-raspberry-pi.rst`, `installation-manual-old.rst`,
      `first-node-pi-dongle.rst`, `node_help/setup.cpp.rst`,
      `projects_help/recap_IoT_Forest.rst`) to point at `/menu/`.
- [ ] **Finish the Textual menu migration.** `iot menu` now starts the Textual
      menu with a classic fallback. Port the remaining Node.js-only flows and
      the `bin/wifi_setup_*` / `bin/wifi_openwrt_*` prompts into Textual
      screens, then retire `bin/user_menu.js` and `bin/user_menu-python.py`.
- [x] **Install `textual-serve` in the environment.** Added `textual-serve`
      to `lib/iot_installs/requirements.txt` so `iot_install` and `iot upgrade`
      provide it for `iot menu server`.
- [ ] **Deduplicate the menu requirements.** `lib/iot_menu_new/requirements.txt`
      repeats the `textual`, `textual-serve`, and `paho-mqtt` pins now in
      `lib/iot_installs/requirements.txt`. Keep one source of truth.
- [ ] **Remove the duplicate Textual prototype.** `lib/iot_menu_new/iot_menu_main.py`
      duplicates menus and screens that already exist under `menus/` and
      `screens/`.
- [x] **Fix the WiFi helper scripts.** `setup_iotempowerconf` now writes to
      `$IOTEMPOWER_ROOT/etc/iotempower.conf` and uses the `IOTEMPOWER_AP_*`
      values from `etc/wifi_credentials`; `wifi_credentials_temp` keeps the
      entered MQTT IP and `setup_systemconf` uses it; `wifi_setup_global` drops
      the nonexistent `bin/wifi_credentials` source. `wifi-gateway` edits
      `/boot/wifi.txt` again, like the classic menu. The unused
      `setup_iotempower_config` duplicate now delegates to `setup_iotempowerconf`.

## Testing

### LLM-friendly hardware testbed

Goal: let an agent run compile, flash, deploy, capture logs, and assert
behavior without a human touching wires or pressing buttons for the normal
path. Native Linux host; no WSL, usbipd, or desktop sleep in the loop.

- **Host:** dedicated always-on mini PC (Debian/Ubuntu) with SSH, IoTempower
  installed normally for a `test` user in `dialout`, no sleep/suspend. Agent
  gets narrow sudoers entries only for testbed commands (not broad sudo).
- **USB and serial:** powered USB hub with per-port power switching
  (`uhubctl`-compatible model, or a USB HID relay board switching 5V per
  board). Prefer boards with USB-UART bridges that have unique serial numbers
  (CP2102/FTDI); avoid no-serial CH340 clones. Map stable udev symlinks such
  as `/dev/iot-wemos` and `/dev/iot-esp32` by `ID_SERIAL`/`ID_PATH` so
  `/dev/ttyUSB0` renumbering never matters.
- **Boards:** start with a Wemos D1 Mini (ESP8266) plus button/LED shield and
  a plain ESP32 DevKit with USB-UART (both have reliable DTR/RTS auto-reset).
  Keep one ESP32-C3 or C6 and an M5StickS3 for compile/OTA/manual checks.
  M5StickS3 needs a physical power/button dance; either keep it manual or
  wire a relay/optocoupler to its power and buttons before expecting full
  unattended runs.
- **Network:** isolated lab SSID/VLAN on a dedicated travel/router (static
  DHCP leases, no client isolation, 2.4GHz) with the MQTT broker on the test
  host. Test OTA reverse connections on the native Linux host, not WSL.
  Firewall either off on the isolated lab segment or explicit allow for TCP
  8266; place the broker at a fixed `IOTEMPOWER_MQTT_HOST`.
- **Test devices and fixtures:** GPIO loopback jumpers (output pin wired back
  to input), known LED/button pins, an I2C sensor/display at fixed addresses,
  and known resistor dividers for analog inputs. For ultrasonic sensors use a
  fixed rail with hard targets at 25 cm, 50 cm, 1 m, and 2 m, proper 5V supply
  and ECHO dividers for both a plain HC-SR04 and the SR04-M2. Add an 8-channel
  cheap fx2lafw logic analyzer on the hub and `sigrok-cli` so the agent can
  capture and assert TRIG/ECHO, PWM, and I2C timing from the host.
- **Testbed wrapper:** maintain `testbed.yaml` (board IDs, serial symlinks,
  power port, board type, MAC/IP, MQTT topics) and small commands:
  `testbed reset|power-cycle`, `testbed flash-serial`, `testbed deploy-ota`,
  `testbed capture-serial --seconds`, `testbed mqtt-wait`, `testbed health`.
  Commands must be non-interactive (`IOTEMPOWER_NO_PROMPT=1`), save timestamped
  logs, time out, and retry with a power cycle on failure.
- **Automation coverage:** compile matrix in CI, then hardware serial flash,
  OTA deploy, MQTT publish/subscribe, button/LED loopback, analog/I2C and
  ultrasonic readings, sleep/wake where controllable, and recovery after a
  forced power cycle. Windows `.bat` export tests stay on a Windows runner or
  one manual laptop until a Windows test rig exists.
- **First milestone:** one Wemos D1 Mini and one ESP32 DevKit with stable
  serial symlinks, per-port power control, shared MQTT broker, and wrapper
  scripts for flash/capture/deploy. Add the M5StickS3 and sensors after the
  unattended baseline works.
- **Rough budget:** mini PC (~120-200 EUR), switchable USB hub or relay
  (~40-80 EUR), boards/sensors (~100-150 EUR), logic analyzer (~15-40 EUR),
  router (~30-60 EUR), target rail/fixtures (~20-50 EUR): about 350-550 EUR.

### ESP32 emulator evaluation (CachyOS)

Useful for CI and fast logic checks, not a replacement for the hardware
testbed. **Chosen path (ADR-023):** build the emulated ESP test environment
on the Espressif QEMU fork and connect firmware to MQTT through its
OpenCores Ethernet device. This requires generic Ethernet support across the
supported ESP hardware platforms. UART stays for logs and control, not as
the MQTT transport. ESP-NOW bridging is later work.

- **Espressif QEMU fork** (`github.com/espressif/qemu`): models ESP32 and
  ESP32-S3 with `qemu-system-xtensa`, and ESP32-C3/C6 with
  `qemu-system-riscv32`. Confirmed working: CPU, flash, UART console, timers,
  interrupt matrix, GPIO strap, flash MMU, crypto, SD/MMC, TWAI, LEDC (ESP32
  only), and OpenCores Ethernet. Missing: WiFi, Bluetooth, USB, I2C, I2S,
  RMT, general SPI, ULP, and the GPIO matrix/IOMUX. OpenCores Ethernet is a
  host convenience, not a real ESP32 peripheral; ESP-IDF uses it with
  `CONFIG_ETH_USE_OPENETH`, and IoTempower will wire it into its Ethernet
  transport. Stock QEMU on CachyOS/Arch does not include these machines;
  use prebuilt Espressif releases or the AUR `qemu-esp-xtensa-git` package
  (RISC-V targets may need a source build with
  `--target-list=riscv32-softmmu`).
- **Wokwi** (browser): optional student pre-study warm-up only, for learners
  without hardware. It supports ESP32, S3, C3, C5, C6, and P4 with GPIO,
  interrupts, I2C, SPI, UART, LEDC/PWM, RMT, ADC, and WiFi, and renders
  buttons, LEDs, I2C sensors, and an HC-SR04. Limits: no real RF, timing,
  electrical faults, or USB flashing; not every library or board peripheral
  (M5Unified/display stacks) is modeled.
- **Wokwi licensing caveat:** the `wokwi-cli` source is MIT, but the
  simulator is a hosted service, so installing the binary locally does not
  avoid the Wokwi Terms of Service. Wokwi grants the service for personal
  and non-commercial use; the VS Code extension is free for open source
  projects on GitHub with an OSI-approved license that are not commercialized.
  Free CI is limited (about 50 simulation minutes per rolling 30 days, 5
  minutes per session). Do not use Wokwi for mandatory course tests or CI;
  contact Wokwi before institutional teaching use.
- **Other options:** Renode has no mature ESP32 support today. Watch the
  newer Rust `esp-emulator` (S3/RISC-V variants, WiFi/BLE/Ethernet) and
  Velxio (browser ESP32 emulator with GPIO/I2C/SPI/WiFi), but do not depend
  on them yet.

Effort and TODO:

- [ ] **Generic Ethernet transport across supported ESP platforms**
      (~3-5 days): add an optional Ethernet backend behind the existing
      network transport (WiFi stays the default). Cover ESP32, ESP32-S2/S3,
      ESP32-C3/C6 where supported (EMAC/RMII PHYs and SPI Ethernet modules
      such as W5500/W5100), and ESP8266 through supported SPI Ethernet
      hardware where a library path exists. Add config/board settings,
      network bring-up, docs, examples, and a compile matrix for every
      supported ESP board with Ethernet enabled and disabled. Check what can
      be shared between Arduino-ESP32 `ETH` and ESP-IDF `esp_eth`.
- [ ] **Wire QEMU OpenCores Ethernet** (~2-3 days): enable and call the
      ESP-IDF OpenCores MAC/PHY (`CONFIG_ETH_USE_OPENETH`) from the firmware
      build, attach QEMU user-mode NAT or a tap device, verify DHCP and a
      direct MQTT connection to a local broker, then publish/subscribe,
      discovery, and command round trips. Confirm which QEMU targets work
      (ESP32, ESP32-S3, ESP32-C3, and any C6 support) before promising CI
      coverage.
- [ ] **Emulated ESP test runner** (~2-3 days): script that builds or takes
      a node image per target, launches QEMU with Ethernet and UART log
      capture, starts a local broker, injects simulated devices, waits for
      MQTT assertions, and tears down cleanly. Non-interactive with
      timeouts; usable locally and in CI; document the target matrix and
      exclusions.
- [ ] **Virtual devices for emulation** (~1-2 days): simulated
      sensor/button/output devices at device-manager level, because QEMU
      does not model GPIO, I2C, or SPI. Assert filters, timing, topic
      mapping, commands, discovery, and error paths without claiming driver
      coverage.
- [ ] **Native C++ unit tests** (~1-2 days): compile filters, device
      manager, topic naming, and command parsing on the host with small
      Arduino shims (or a PlatformIO `native` env). This catches logic bugs
      such as the filter constructor-order bug without hardware or QEMU.
- [ ] **Keep emulation optional.** Real hardware remains the source of truth
      for WiFi timing/RF, OTA, GPIO/I2C/SPI electrical behavior, and the M5
      boards. Revisit `esp-emulator`/Velxio only if QEMU proves insufficient.

### Follow-up transports (later)

Serial MQTT bridge and ESP-NOW are follow-up work; Ethernet is the primary
emulated test path.

- **Serial MQTT bridge:** optional firmware `serial` transport plus a Python
  bridge (`iot bridge serial --port /dev/ttyUSB0`, `--tcp` for QEMU) that
  maps publish/subscribe/incoming commands to the local broker. Useful for
  tethered nodes and serial bring-up, but not the primary test path. Use
  length-prefixed or COBS frames and a sync handshake so boot logs do not
  confuse the bridge.
- **ESP-NOW gateway (later):** implement ESP-NOW as a transport for nodes
  and an ESP32 gateway that maps sender MAC to node topic and relays to
  MQTT. Reuse `lib/esp_dongle` or add a gateway mode. Handle the 250-byte
  ESP-NOW payload limit with chunking, peer pairing and encryption, and
  document that OTA over ESP-NOW needs a chunked protocol or stays on WiFi.
  The gateway is also a practical classroom radio base station when WiFi is
  congested.
- **Rough effort (AI-assisted):** generic Ethernet transport ~3-5 days;
  QEMU OpenCores glue ~2-3 days; emulated runner plus virtual devices
  ~3-5 days; native C++ tests ~1-2 days. Serial bridge and ESP-NOW gateway
  are separate follow-ups (ESP-NOW MVP ~4-7 days).

- [x] **Run the M5StickS3 hardware check** in `doc/testing.rst` on the
      connected board: display, IMU, buttons, speaker tones, battery, MQTT,
      and OTA deploy pass.
- [x] **M5StickS3 indefinite sleep and shutdown.** `shutdown` and indefinite
      `sleep` both power off and wake on the power button.
- [ ] **M5StickS3 pre-sleep status.** `sleep <ms>` deep-sleeps before
      `sleeping_for_<ms>ms` is delivered. Publish it inline or delay the sleep.
- [ ] **Run the GitHub Actions compilation workflow once** to confirm the new
      `m5sticks3`, `melody`, and `sleep_mgr` PR set.
- [x] **M5Stack Fire hardware check:** display, buttons, speaker, led bars,
      IMU, battery, charging, timed and indefinite sleep, shutdown.
      Unplugging USB restarts the board (IP5306 switchover, hardware).
- [x] **M5Stack Core Basic hardware check:** display, buttons, speaker,
      battery, charging, and over WiFi and MQTT the button and battery topics
      plus a timed `sleep` via `sleep_mgr/set`. OTA deploy not tested.

## Done in this pass (2026-12-16)

- [x] Added the `m5core_basic` and `m5core_fire` node types (M5Unified, the
      `m5stickc_plus2` drivers) with examples; `sleep_mgr` reports battery
      and charging on them.
- [x] Fixed a spurious low phase of debounced `input` devices after start:
      the debouncer was seeded before `pinMode()`, so every debounced button
      reported "pressed" once and fired `on_change`.

## Done in this pass (2026-12-13)

- [x] Moved agent instructions to `AGENTS.md`; Copilot now points there.
- [x] Added `doc/architecture-decisions.rst` and linked it from the docs
      index.
- [x] Added warning and TODO comments to the M5StickS3 microphone example
      and the sleep-manager battery buffer.
- [x] Added `doc/node_help/` pages for the I2S audio stack and linked all
      new commands.
- [x] Linked `sleep_mgr` in the command index and fixed its topic and command
      examples to use milliseconds.
- [x] Listed the new ESP32 and M5 boards in `doc/hardware.rst` and added an
      M5StickS3 project page.
- [x] Fixed the deploy lock warning (#22): `bin/deploy` checked `$resulth`
      instead of `$result`, so the message never printed.
- [x] Corrected the generic sleep manager header to the real status topic,
      `<node>/sleep_mgr`.
- [x] Merged the microphone sample rate into one
      `IOTEMPOWER_MIC_SAMPLE_RATE` constant.
- [x] Removed the double `iotempower_dev_` prefix: `IOTEMPOWER_DEVICE_` now
      uses a `<name>_obj` backing object and keeps the `IN()` reference
      `iotempower_dev_<name>`, so method chaining still works.
- [x] Renamed the `tone` command to `melody` (#242); `rtttl` is the alias.
      Removed the `BEEP` workaround from the M5StickS3 example.
- [x] Consolidated the sleep manager into one driver. M5 battery, charging,
      USB, and shutdown are guarded by `IOTEMPOWER_M5_POWER`.
- [x] Replaced the hand-rolled battery ring buffer and median with
      `Filter_Moving_Median`; the 1 Hz report throttle remains.
- [x] Stopped `test_compilation.py` from wiping the shared PlatformIO cache.
- [x] Removed the unused `tests/data.py`; `doc/testing.rst` now points to
      `conf_data.py` and `test_compilation.py`.
- [x] Added `m5stickc_plus2`, `melody`, `virtual`, `i2s_player`, and
      `sd_audio` to the compilation matrix.
- [x] Added `tests/test_deploy_lock.py` to guard the #22 lock warning.
- [x] Added `m5sticks3`, `melody`, and `sleep_mgr` to the PR CI smoke set.
- [x] Fixed the `Filter_Moving_Median` fill phase; the M5 battery level now
      reports a real percentage instead of `-2147483648` (ADR-013).
- [x] Documented the M5StickS3 flash and boot button sequence in
      `doc/deployment-process.rst`.
- [x] Fixed M5StickS3 timed deep sleep: the board has no RTC chip, so use the
      ESP32 timer instead of `Power.timerSleep`; `sleep 10000` wakes and
      reconnects (ADR-014).
