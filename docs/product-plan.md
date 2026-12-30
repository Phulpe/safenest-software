# SafeNest: Plan for the Real Product (Hardware and Software)

Draft, 8/12/2026. This plan goes from today's prototype to a kit that can be installed in real homes and sold. Dates up to the final (4/2027) follow the competition plan; dates after that are **proposals**. Prices and power figures not yet checked are marked **TBD** or **estimate**; do not put them in pitch material until verified (`so-lieu-dung-duoc.md` rule).

---

## 1. What "the real product" is

A family buys a **SafeNest kit**, installs it in about 30 minutes with a phone app, and after 1–2 weeks of silent learning it protects an older relative 24/7, including during power cuts.

**The kit:**

| Item | Qty | Role |
|---|---|---|
| **SafeNest Hub** | 1 | Brain at home: detection, routine learning, alerts; built-in bell, light, "Checked" button, backup battery, 4G |
| **Sensing nodes** | 2–4 | Small plug-in units, one per key area (bedroom, bathroom side, living room) |
| **Bathroom door sensor** | 0–1 | Optional, independent confirmation |
| **Sensing router** | 1 | The family's old router, or one bought for the kit. Only sends the signal the nodes measure; the home router keeps doing normal internet (`hai-router.md`) |
| **Router backup (12 V mini UPS)** | 1 | Keeps the sensing router, the signal source, alive during power cuts |
| **Phone app** | — | Setup, alerts, "Correct / False alarm", family members, weekly report |
| **Cloud service** | — | Heartbeat watch, alert delivery, updates (monthly subscription) |

**Product requirements (targets, to be measured):**

| Area | Target |
|---|---|
| Detection | Abnormal lying still detected in drills; exact rate set after pilot data |
| False alarms | Few enough that families keep it on; key metric = false alarms per home per week |
| Alert delay | Step 1 (bell) within minutes of abnormal stillness; step 2 (family) about 1 min after no response |
| Uptime | ≥99% from heartbeat |
| Power cut | Alert at once; about 2 h full protection; about 10 h staged; never silent |
| Privacy | No camera, no mic; raw CSI never leaves the home |
| Installation | Non-technical family member, about 30 min, guided by the app |
| Positioning | Safety alert system, **not a medical diagnostic device** |

## 2. Hardware

### 2.1 Sensing node

| Topic | Prototype (now) | Product |
|---|---|---|
| Chip | ESP32-S3 dev board with antenna (139,080 – about 260,000 đ each, checked in note 02) | ESP32 module on SafeNest's own PCB. Evaluate **ESP32-C6** (Espressif's recommended chip for CSI) vs S3 |
| Antenna | Board antenna or IPEX | External IPEX antenna (Espressif: better than PCB antenna for CSI) |
| Form factor | Bare board + USB cable | Wall-plug unit (like a night light) so it sits at a fixed height and is hard to move |
| Power | USB from wall | Mains → 5 V inside, plus a **small protected backup cell** so it keeps sensing for stage 1–2 of a power cut (about 0.5 W estimate) |
| Indicators | — | 1 status LED (OK / no signal / setup) |
| Setup | Flash by cable | Pair with hub by app (BLE or Wi-Fi provisioning) |

### 2.2 Hub

| Topic | Prototype | Product |
|---|---|---|
| Computer | Laptop → Raspberry Pi 5 | Linux compute module (Raspberry Pi CM-class or similar). Choose after measuring how much computing the final model needs; a smaller, lower-power board may be enough |
| Bell | Separate buzzer + LED | Built-in loudspeaker (spoken alert, e.g. "Someone may need help in the bathroom") + bright flashing light |
| Button | — | Large "Checked / I'm OK" button for the older person or family at home |
| 4G | — | Cat-1 or Cat-4 4G module with SIM; power draw **TBD**, measure peaks |
| Backup battery | Power bank | Built-in UPS with no gap at switchover; LiFePO4 or protected cells; battery % readable by software; mains-loss detection |
| Size of battery | — | About 13,000–24,000 mAh equivalent for 10 h (estimate, see `battery-and-power-outage.md`) |
| Enclosure | Open | Plastic case; 3D printed for pilots, injection molded at scale |

### 2.3 Router backup

Off-the-shelf **12 V mini DC UPS** (common product) sized for about 6 h of router power (about 20,000–23,000 mAh, estimate). Sold in the kit or recommended. **Decision 30/12/2026:** a separate old router is the signal source. An ESP32 transmitter stays as the fallback (section 6).

### 2.4 Hardware stages

| Stage | When (proposal) | Output |
|---|---|---|
| **Dev boards** | now – 1/2027 | ESP32-S3 boards, laptop/Pi hub, buzzer; Milestones A and B |
| **Pilot kit** | 1 – 3/2027 | Pi 5 hub in 3D-printed box, USB power banks, nodes in printed cases; 2–3 homes |
| **EVT** (first own PCBs) | 5 – 8/2027 | Node PCB + hub carrier board, 4G, UPS; 5–10 kits; bench + power-cut tests |
| **DVT** (design verified) | 9 – 12/2027 | Fixed design, final enclosure, 20–50 kits for beta homes; start certification |
| **PVT / small batch** | 2028 | 100–500 kits via contract assembly; production test jig |

### 2.5 Compliance and safety (to check, not yet researched)

- Radio type approval in Vietnam for 2.4 GHz devices and 4G terminals. Using **pre-certified modules** (ESP32 module, 4G module) should simplify it; confirm with the regulator.
- Battery safety and transport certificates for the backup cells.
- Electrical safety for mains-powered units.
- Personal data rules in Vietnam (Decree 13/2023/ND-CP and the newer personal data protection law); activity data about older people is sensitive.

### 2.6 Bill of materials (prices TBD)

| Item | Per kit | Price |
|---|---|---|
| ESP32 module + PCB + antenna + case + backup cell | ×2–4 nodes | TBD (dev board 139,080 – about 260,000 đ) |
| Hub compute module + carrier PCB | 1 | TBD |
| 4G module + antenna + SIM | 1 | TBD |
| UPS board + battery | 1 | TBD |
| Speaker, light, button, case | 1 | TBD |
| 12 V router mini UPS | 1 | TBD |
| Door sensor | 0–1 | TBD |
| Packaging, manual | 1 | TBD |

Task: fill this table with real quotes before setting the kit price.

## 3. Software

### 3.1 Architecture

```
[Sensing node firmware] --CSI features--> [Hub software] --events + heartbeat--> [Cloud] --> [SafeNest phone app (own, no third-party messengers)]
                                               |
                                               +--> bell, light, button (in the home)
```

### 3.2 Node firmware (ESP-IDF)

| Function | Notes |
|---|---|
| CSI capture | Based on Espressif esp-csi; fixed channel and rate; timestamps |
| Light pre-processing | Amplitude, downsampling, packet-loss counters; reduces data sent to hub |
| Transport to hub | UDP or ESP-NOW on the local network |
| Health | Watchdog, auto-reconnect, report signal quality and battery |
| Provisioning | Pair with hub via app |
| OTA updates | Signed firmware, rollback if update fails |
| Power modes | Normal / critical-zone / off, commanded by hub during a power cut |

### 3.3 Hub software (Linux services)

| Service | Job |
|---|---|
| **Ingest** | Receive CSI from nodes, align time, detect missing nodes |
| **Detection** | Features + model per zone: empty / moving / still |
| **Routine learning** | Per home, per zone: normal durations by time of day (e.g. bathroom about 10 min); silent learning for 1–2 weeks |
| **Decision state machine** | Present → still → still beyond the home's normal → suspected incident; possible-fall signal only shortens waiting |
| **Escalation** | Bell + light → wait for "Checked" (about 1 min) → family alert; who is home detected from family phones on Wi-Fi |
| **Power manager** | Detect mains loss, read battery %, run the staged 10-hour plan, send stage messages |
| **Connectivity manager** | Home internet → 4G failover; queue events when offline |
| **Heartbeat** | Regular "still alive" to cloud |
| **Local storage** | Events, feedback, settings (e.g. SQLite); raw CSI deleted after processing |
| **Updates** | Safe update with rollback (A/B); model updates separate from software |
| **Security** | Device certificate, TLS to cloud, no open ports, disk encryption for stored data |

### 3.4 Cloud

| Part | Job |
|---|---|
| MQTT broker + API (FastAPI) | Receive events and heartbeats; device registry |
| Database | Homes, devices, family members, events, feedback |
| **Heartbeat watcher** | No heartbeat → "SafeNest lost connection" to family; independent of the hub |
| **Notification service** | Alerts to the SafeNest app only, no third-party messengers (decision 28/12/2026); retry until someone confirms |
| Device management | Firmware and model rollout in stages, remote diagnostics |
| Admin dashboard | Support team view: device health, false-alarm rates |
| Weekly report (LLM) | Easy-to-read summary; **never** in the emergency path |
| Data analytics | False alarms per home per week, detection in drills, uptime |

### 3.5 Phone app

| Screen | Purpose |
|---|---|
| Setup wizard | Create home, add family, pair hub and nodes, place nodes (with placement tips), test bell |
| Status | Each zone OK, power, battery %, internet/4G, last heartbeat |
| Alerts | Clear message + location; "On my way", "Correct", "False alarm"; quick call to nearby relative or 115 |
| Snooze | Max about 1 hour; other members notified; long stillness still alerts |
| Privacy | Exclude zones; what data is kept; delete account |
| Weekly report | Activity summary |

The team builds its own Android app; Khang designs it and Phulpe codes it. The hub already offers `GET /alerts` and `POST /command` for it (`docs/app-api.md`). No Telegram, Zalo or other third-party messenger.

### 3.6 Machine learning workflow

1. **Data:** every session logged (date, home, router, channel, node position, scenario, person); labels at capture time.
2. **Baseline first:** CSI variance threshold, esp-radar; then Random Forest; small CNN/LSTM only if better on the same test set.
3. **Honest evaluation:** split by day, then **leave one home out** (train on other homes, test on an unseen one).
4. **Per-home adaptation:** silent learning + family feedback adjusts thresholds.
5. **Model registry:** each model versioned with its test results; rollout in stages; rollback possible.
6. **Monitoring:** false alarms and missed drills tracked per model version.

### 3.7 Software stages

| Stage | When | Output |
|---|---|---|
| Data + baseline | now – 13/12/2026 | **Milestone A**: can CSI tell lying still from an empty room? |
| MVP v0 | → 10/1/2027 | **Milestone B**: hub state machine, bell, alert in own app, heartbeat, 1 home |
| Pilot v1 | → 7/2/2027 | **Milestone C**: silent learning, feedback, power-cut stages (basic), 2–3 homes |
| Competition | → 4/2027 | Stable demo, leave-one-home-out results, power-cut demo |
| Product beta | 5 – 12/2027 | App, OTA, 4G failover, cloud device management, security review |
| Launch | 2028 | Support tools, staged rollout, monitoring |

## 4. Testing plan

| Test | What it proves |
|---|---|
| Drill scenarios (young team members on a mattress) | Detection and delay per zone |
| 24/7 pilot logging | False alarms per home per week |
| Leave-one-home-out | Works in a home it never saw |
| Router change / node moved | How long recalibration takes |
| Power cut (unplug mains) | No reboot, alert arrives, stage timing, battery hours |
| Internet cut | 4G failover, cloud heartbeat alert |
| Multi-person / pets / fans / curtains | Robustness to common noise |
| Long run (weeks) | Stability, memory leaks, update safety |

## 5. Team and help needed (max 3 members)

| Person | Owns |
|---|---|
| 1. Hardware + firmware | Nodes, hub hardware, power, data capture |
| 2. AI + backend | Models, hub software, cloud, alerts |
| 3. Business + users | Survey, pilots, feedback, report, pitch, compliance research |

External help to seek during incubation: PCB/enclosure design mentor, mobile app developer, geriatric care mentor, legal advice on data and device rules.

## 6. Key decisions still open

| Decision | Options | When to decide |
|---|---|---|
| Can CSI do the job? | Continue / add door sensor or small radar | **Milestone A, 13/12/2026** |
| Signal source | Separate old router (current, 30/12/2026) / dedicated ESP32 transmitter (lower power, same in every home) | After router-vs-ESP32 comparison test |
| Node chip | ESP32-S3 / ESP32-C6 | EVT |
| Hub computer | Pi 5 / compute module / smaller board | After measuring model compute needs |
| 4G module | Cat-1 / Cat-4 | EVT, after power + price check |
| Family channel | **Decided 28/12/2026: own SafeNest app**, no third-party messengers | Done; Android app (decided 28/12/2026) |
| Node backup power | Small cell in each node / none | EVT |

## 7. Biggest risks

| Risk | Why it matters | Response |
|---|---|---|
| CSI can't reliably tell lying still from empty room | Core idea fails | Milestone A; fallback sensors |
| **Old router differs in every home** | Different signal source, position and model in each home; accuracy may vary | List of tested models, silent learning, placement guide, keep ESP32-transmitter option open |
| Too many false alarms | Families switch it off | Routine-based thresholds, escalation, feedback |
| Several people / pets at home | Confuses detection | Pilot in such homes; alert only on older person's zones/times |
| Certification and battery safety | Can't sell legally | Pre-certified modules; start early in DVT |
| Hardware cost too high | Price families won't pay | Real BOM quotes; survey willingness to pay |
| Small team | Too much to build | Cut features before moving milestones; seek mentors |

## 8. Next 4 weeks (concrete)

1. Finish CSI capture and baseline → **Milestone A, 13/12**.
2. Measure real power of ESP32 node, Pi 5, and (if available) a 4G module with a USB meter.
3. Run the router vs ESP32-transmitter comparison on the same scenarios.
4. Start the BOM price table with real quotes.
5. Hub state machine + bell + alert in own app + heartbeat → **Milestone B, 10/1**.
