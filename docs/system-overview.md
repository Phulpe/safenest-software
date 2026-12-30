# SafeNest: Whole-System Overview

Summary of the design as of 7/12/2026, compiled from the team's documents (`ho-so-dang-ky-vong-1.md`, `pitch-vong-2-v2.md`, `ke-hoach-phan-cung-phan-mem.md`, `ke-hoach-phan-mem.md`, `battery-and-power-outage.md`). Figures marked "verified" come from `so-lieu-dung-duoc.md`; everything else is a design target or estimate.

---

## 1. The idea in one sentence

SafeNest turns the home's Wi-Fi into an invisible sensor that notices when an older person **lies still abnormally** (after a fall, fainting or a stroke) and calls for help in steps, with no camera and nothing to wear.

## 2. The problem

- Falls caused about 842,000 deaths worldwide in 2023; 71% were people aged 60+ (WHO, verified).
- In Vietnam, the share of older people living alone rose from 9.68% to 13.74% between 2009 and 2019 (verified).
- The most dangerous part is often not the fall itself but **lying there for hours with nobody knowing** ("long lie").

Why current solutions fall short:

| Solution | Gap |
|---|---|
| Camera | Not accepted in bedrooms and bathrooms; privacy concerns |
| Smartwatch / wristband | Must be remembered and charged; taken off to bathe or sleep |
| Emergency button | Useless if the person has fainted |
| Fall detectors in general | Many false alarms, so families switch them off |

## 3. The parts

```
Old router ───Wi-Fi signal──► ESP32 node (bedroom)  ─┐
                              ESP32 node (bathroom) ─┼──► Hub at home ──► Bell + flashing light
Door sensor (bathroom, optional) ────────────────────┘        │
                                                              └──► Internet / 4G ──► Server ──► Children's phones
```

| Part | What it does |
|---|---|
| **Home router** | Normal internet for the family. Not used for sensing. |
| **Old router (sensing router)** | A spare router whose only job is to send the signal the ESP32 nodes measure. Cabled to the home router so alerts can reach the internet. Decided 30/12/2026, not yet measured; see `hai-router.md`. |
| **ESP32 nodes** (2 in MVP; ESP32-S3 with antenna) | Listen to the Wi-Fi signal and measure how a body changes it (CSI). Signal passes through walls. No images, no sound. |
| **Bathroom door sensor** (optional) | Cheap, independent confirmation that someone went into the bathroom. |
| **Hub** (laptop, later Raspberry Pi) | Runs detection on site, learns the home's routine, decides when to alert, drives the bell. |
| **Bell + flashing light** | Step-1 alert in a shared area of the home. |
| **4G module** | Backup channel when home internet is down. |
| **Server** (MQTT + FastAPI) | Receives events and the heartbeat; sends alerts to family. Never receives raw CSI. |
| **Family channel** (own SafeNest Android app, designed by Khang, coded by Phulpe; no third-party messengers) | Alerts with "Correct / False alarm" buttons. |
| **Simple web dashboard** | View events, feedback, heartbeat. |

## 4. How detection works

1. **Wi-Fi sensing (CSI):** when a person moves or breathes, the Wi-Fi signal changes in a characteristic way. The model reads these changes to know, per area: is someone there, moving, or still.
2. **Detect abnormal stillness, not the fall moment.** Catching the fall itself causes many false alarms. SafeNest instead looks for stillness that is unusual **for this home's own routine**, for example still in the bathroom far longer than Grandma's usual 10 minutes.
3. **A possible fall only raises attention** (shortens the waiting time); on its own it never rings the bell.
4. **Accuracy over speed:** the team deliberately accepts an alert a few minutes later in exchange for far fewer false alarms.
5. **Silent learning, 1–2 weeks after installation:** the system only records; the family marks "correct / wrong"; the model adapts to the home before real alarms are switched on.
6. **Model path:** start with a simple baseline (CSI amplitude variance, esp-radar). Use machine learning (Random Forest, then small CNN/LSTM) only if the baseline is not good enough.

## 5. How alerts work (escalation)

1. **Step 1, in the home:** the bell says something like "Someone may be in danger in the bathroom", with a flashing light. A family member at home checks and presses **"Checked"**.
2. **Step 2, family far away:** if nobody responds within about 1 minute, **or nobody is home** (no family phone connected to the Wi-Fi), SafeNest calls and messages the children, with quick-call buttons for a nearby relative or 115.
3. **Backup:** 4G sends the alert if home internet is down.

A false alarm therefore usually costs a few seconds at home, not a panicked call to the children.

## 6. Preventing alarm fatigue

- No permanent "off" button; snooze only, for at most about 1 hour.
- When someone snoozes, the other family members are told.
- Long stillness always triggers a call, even while snoozed.
- Every "Correct / False alarm" answer helps the model make fewer mistakes.

## 7. Privacy

- Raw CSI is processed at home and deleted; only events leave the house (e.g. "possible lying still – bedroom – 21:14").
- No camera, no microphone.
- Families can exclude private areas.
- Weekly reports only cover the grandparents' areas, or times when they are home alone.

## 8. Reliability: never fail silently

A safety system that stops working without telling anyone is worse than none, because the family believes the person is protected. So SafeNest always reports its own state.

**Heartbeat:** the hub sends a regular "still alive" signal. If the server stops receiving it, the children get "SafeNest lost connection", whatever the cause (power cut, broken device, no internet).

### 8.1 When the power goes off

All power and battery figures in this section are **estimates**, not measurements; they must not go into pitch material until the bench test confirms them.

**What uses power (estimates):**

| Part | Power |
|---|---|
| Sensing router (old router) | about 10 W (the biggest user) |
| Hub (Raspberry Pi 5) | about 2–3.5 W |
| 4G module | unknown, budget about 1–2 W |
| Each ESP32 node | about 0.5 W |
| **Whole system** | **about 13–17 W** |

Battery maths: `Wh = mAh ÷ 1000 × 3.7`; `hours ≈ Wh × 0.7–0.8 ÷ watts`. Example: 10,000 mAh ≈ 37 Wh.

**The 10-hour staged plan:**

| Time after cut | Mode | What runs | Message to the children |
|---|---|---|---|
| **0 h** | Alert | — | "Power is out. SafeNest is on battery, full protection for about 2 hours." |
| **0–2 h** | **Full protection** | Router + all nodes + hub + 4G | — |
| **2–6 h** | **Critical zones only** | Router + bathroom/bedroom node + hub + 4G; other nodes off | "Saving battery: now watching only the bathroom and bedroom." |
| **6–10 h** | **Alerts and heartbeat only** | Hub + 4G; no sensing | "Room sensing is off, alerts only. Please arrange for someone to check in, or bring power." |
| **about 9 h** | Warning | — | "Battery low, about 1 hour left." |
| **about 10 h** | Shutdown | — | "SafeNest is off. Please check on Grandma." |
| **Power returns** | Recover | Everything; battery recharges | "Power is back, full protection restored." |

**Batteries (sensing router as the signal source; the home router is not needed for sensing):** the plan needs about 32,000–47,000 mAh in total, split in two:

| Battery | Powers | Size (estimate) |
|---|---|---|
| A. 12 V mini DC UPS | Sensing router, about 6 h | about 20,000–23,000 mAh |
| B. 5 V UPS with true pass-through | Hub + 4G + nodes, full 10 h | about 13,000–24,000 mAh |

When battery A runs out, the router stops, sensing ends by itself, and the hub moves to alerts-only and tells the children.

**MVP / competition:** one 10,000 mAh power bank on the hub alone gives about 4–7 hours of alerts and heartbeat, enough to demonstrate "never goes silent when the power is cut".

**Rules:**
1. Switch stages by remaining battery %, not only by the clock (old or cold batteries drain faster).
2. The server watches the heartbeat and alerts the children itself if the hub goes quiet.
3. A real lying-still alert always has top priority.
4. No gap at switchover: use a real UPS, because many power banks blink off when mains drops and reboot the hub.
5. Raspberry Pi 5 needs up to 5 A at 5 V.
6. Use protected cells or LiFePO4 in an older person's home.
7. During a cut, alerts go through 4G because home internet is off.

**Option under consideration (not decided): ESP32 transmitter.** One extra ESP32 board sends the signal the nodes measure, in place of the old router; the home router stays for internet. It would draw about 0.5 W instead of about 10 W, so the 10-hour plan would need only about 25,000–30,000 mAh. Espressif's esp-csi supports this (`csi_send` / `csi_recv`). It would have to be used all the time, since switching signal source changes the learned pattern, and it still needs a comparison test against the router.

**Bench test to confirm:** USB meters on every part (especially 4G); unplug mains and check there is no reboot and the alert arrives; time each stage; check the server alerts when the hub goes silent.

Full detail and sources: `battery-and-power-outage.md`.

## 9. Role of the LLM

Outside the emergency path only: it writes easy-to-read alert text and a **weekly activity summary**. Detection and the decision to alert are done by the team's own model at home, because an LLM can be wrong.

## 10. Users and business

| Who | Role |
|---|---|
| Older people 60+ living alone or alone during the day (especially with heart disease, blood pressure issues, or past falls) | Protected users |
| Their children, 25–45, working or living far away | Payers (B2C) |
| Telecom operators (VNPT, Viettel, FPT) | Partners: offer SafeNest as a value-added service built into their routers (B2B2C) |
| Elderly care homes; later health insurers | Organisational customers |

Revenue model: device kit + monthly subscription (alerts, calls, weekly report). Price not yet set; based on the survey, not guesses.

## 11. Status and roadmap

| Milestone | Date | Must show |
|---|---|---|
| Hardware ordered, CSI streaming | early Dec 2026 | 30 min of CSI with no drops |
| **A** | 13/12/2026 | Baseline table: can CSI tell "person lying still" from "empty room"? If not, change architecture (door sensor or small radar), don't force it. |
| **B** | 10/1/2027 | MVP v0 in 1 home, 2 areas: bell, phone alert, heartbeat |
| **C** | 7/2/2027 | Pilot in 2–3 homes, ≥2 weeks each: false alarms per home per week, detection rate in drills |
| Semifinal (English pitch) | 3/2027 | Results from a home the model never saw |
| Final | 4/2027 | |

Safety in testing: young team members act out lying still on a mattress; no tests with older people at this stage.

Key measurements: detection rate in drills, **false alarms per home per week** (most important to users), delay to step-1 and step-2 alerts, CSI packet loss, uptime (target ≥99%), accuracy drop in a new home.

## 12. Honest limits / open questions

- Accuracy and false-alarm numbers do not exist yet; the team will measure them.
- Accuracy may drop when the home, furniture or router changes; hence silent learning and testing on unseen homes.
- Real power draw and battery runtime are estimates.
- Zalo API conditions not yet checked.
- Trademark check for "SafeNest" (close to Google "Nest") still to do.

## 13. Note on older documents

- Interview answer A7 in `phong-van-vong-2.md` was updated on 7/12/2026 to the staged battery plan.
- Registration item (6b) in `ho-so-dang-ky-vong-1.md` (already submitted) still says the hub "broadcasts its own Wi-Fi in place of the router" during a power cut. If asked: "We've since refined the design: a separate old router sends the sensing signal and has its own battery, so the sensing doesn't change during an outage."
