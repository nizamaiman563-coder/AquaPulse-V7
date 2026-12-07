AQUAPULSE V7 | STANDALONE REAL-TIME INTELLIGENCE
================================================
Upgrade of the existing V6 project. Preserve the original dark blue dashboard,
three hardware views, simulation mode, optional ThingSpeak history, MQTT topic,
CA trust and local interlocks. This is a laboratory prototype, not a certified
safety system. No remote actuation or automatic restart is added.

1. POWER FIRST (no laptop required)
Disconnect actuator supply. Turn off and disconnect external controller power.
Power ESP32 via a reliable 5 V USB phone charger (2 A or more), not your laptop.
Keep AquaPulse 2.4 GHz hotspot and internet active. Check live data. If it works,
inspect the external 5 V regulator/wiring before reconnecting actuators.
Permanent option: 24 V main -> separate regulated 5 V controller supply (3 A
capacity suggested) and 12 V actuator supply sized for measured pump inrush and
valve current. Connect controller 5 V to verified VIN/5V input, never 3V3, 12 V
or 24 V. Use one board power input at a time unless its documentation explicitly
permits simultaneous inputs. Verify expansion board power rail routing. Fuse
branches appropriately and connect signal grounds. Use suitable level shifting
for 5 V LCD, HC-SR04 echo, flowmeter and relay input. Fit flyback suppression to
DC valve and appropriate motor suppression. Do not run pump dry or deadhead it.

2. DASHBOARD FIRST (compatible with V6 firmware)
Back up existing GitHub repository and Streamlit settings. In the same repo
root as your current app.py, replace app.py, mqtt_live.py, telemetry.py,
aquapulse_dashboard.html, requirements.txt and test_mqtt_payload.py with the
versions inside dashboard/. Upload the entire dashboard/live_ui/ directory
with index.html and actual.js. Do not flatten it. Old root actual.js is unused.
Keep existing Streamlit secrets; no change to MQTT host, port, topic or CA.
Do not commit credentials. Reboot Streamlit app after files deploy. Select
Real-time MQTT. Monitor the sidebar age and received-message count.
Local run: open Anaconda Prompt, cd into dashboard, then:
  python -m pip install -r requirements.txt
  python -m streamlit run app.py
For local runs create .streamlit/secrets.toml from secrets.example.toml,
using your viewer password and full existing broker CA. Never publish it.
V7 uses a stable-key Streamlit v1 custom component for persistent HTML/DOM.
The Python fragment still sends a bounded 320-sample buffer once per second;
canvas graphs redraw in place. No full HTML regeneration for hardware views.
Age is device sample age at server plus time since frontend update, not a
precise one-way network latency measurement. Stale timeout is 10 s (60 s for
history). RX counts unique accepted samples since subscriber creation, not
all network packets. V6 lacks RSSI/reject telemetry and shows dashes.

3. FIRMWARE
Open firmware/AquaPulse_V7/AquaPulse_V7.ino. Board ESP32 Dev Module.
Fill WIFI_PASSWORD and MQTT_PASSWORD only at the top; ThingSpeak key remains
empty if disabled. Broker host and topic remain unchanged. Arduino libraries:
LiquidCrystal_I2C and PubSubClient; Wire/WiFi/HTTPClient included with ESP32 core.
Verify then upload with actuator power disconnected. Serial 115200, New Line.
GPIO: TRIG19 ECHO18 FLOW27 RELAY26 SDA21 SCL22. Active LOW relay, COM/NO,
NC solenoid valve (powered open). Check actual wiring. LCD worker on separate
task runs I2C 50 kHz, changed rows only, retries missing backpack. An ACK does
not prove LCD glass updates; re-power LCD safely while stopped if necessary.
Sensor target 500 ms; MQTT target 1 s; serial reports ~1 s. Minimum accepted
pulse spacing 3000 us (provisional nominal YF-S201 450 pulses/L, 30 L/min range;
maximum accepted rate about 44.4 L/min). Change only after verifying sensor
spec and calibration. Rejected pulses count since boot; this filter is not a
complete EMI fix. Do not hide spikes or treat flow as calibrated until tested.
Calibration FULL=3.00 cm, EMPTY=21.45 cm remains provisional. Low tank <=20%,
restart >=25%, min flow 2 L/min, 5 s startup grace plus 5 s continuous low flow
trip. Local control does not require Wi-Fi. START only with tank/pump primed.
Commands: START STOP RESET STATUS TEXT PLOT JSON CAL <full> <empty> (RAM only).

4. OPTIONAL BUTTONS (disabled by default)
With power OFF wire START GPIO32 -> normally open momentary contact -> GND;
RESET GPIO25 -> normally open momentary contact -> GND; STOP GPIO33 -> normally
closed momentary contact -> GND. No 5 V on GPIO. For longer wiring use suitable
external 3.3 V pull-ups and noise protection. Enable ENABLE_BUTTONS=true only
when wired. START/RESET are debounced press events, STOP is active when open.
RESET clears eligible fault but does not start. Power-up never starts pump.
STOP button is a software stop, not a certified emergency stop; retain an
independent physical actuator power disconnect. Check buttons with load off.

5. COMMISSIONING
Verify V7 dashboard first using V6 data. Then upload V7 firmware, verify idle
telemetry (no START necessary), compare LCD and serial, verify independent USB
charger operation. With suitable power and protection, supervised wet pump test,
then low-level, low-flow (safe arrangement), invalid sensor, STOP, Wi-Fi loss
and restoration. Never deliberately damage pump. Fault reset requires valid
level >=25%, then manual START. Verify dashboard marks stale on disconnect and
recovers when fresh samples return. Historical data in RAM is not permanent.

6. VALIDATION / LIMITATIONS
Python syntax and JS syntax checked. Chromium isolated frontend test with
synthetic fixtures verified no data, live updates on same DOM, all three views,
and stale watchdog. Actual Streamlit hosting, MQTT networking, ESP32 build and
hardware behavior not tested in this environment. Measure actual response and
power supply under load; no guarantee of 1 s end-to-end latency. Existing V6
secrets can stay unchanged, but rotate previously exposed credentials.
