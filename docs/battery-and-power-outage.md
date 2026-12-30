# SafeNest: Battery and Power-Outage Design

Status: design draft, 7/12/2026. **All power and runtime figures below are estimates, not measurements.** Do not use them in pitch material until the bench test (section 9) confirms them (see `so-lieu-dung-duoc.md` rule).

---

## 1. Why this matters

SafeNest's value is calling someone when an older person lies still abnormally. A safety system that goes **silent** during a power cut is worse than none, because the family believes the person is protected. So the goals are:

1. The children always know when the power is out.
2. Protection continues as long as possible on battery.
3. When the battery can no longer protect, the system says so clearly and hands over to people.

## 2. How the system works (normal power)

```
Old router ───Wi-Fi signal──► ESP32 node (bedroom)  ─┐
 (signal source               ESP32 node (bathroom) ─┤──► Hub (Raspberry Pi) ──► Bell in the home
  only)                                               │         │
                                                      │         └──► Internet / 4G ──► Server ──► Children's phones
```

| Part | Role |
|---|---|
| **Old router (sensing router)** | Sends the Wi-Fi signals the sensors measure (the "light"). **Decision 30/12/2026: a separate old router does this job**, see `hai-router.md`. |
| **Home router** | Normal family internet. Not used for sensing, so it needs no battery for sensing to continue. |
| **ESP32 nodes** (2 in MVP) | Listen to the router's signal and measure how a person's body changes it (CSI). No camera, no microphone. |
| **Hub** (Raspberry Pi or laptop in MVP) | Runs the detection model, learns each home's routine, decides when to alert. |
| **Bell / light** | Step-1 alert inside the home. |
| **4G module** (on the hub) | Sends alerts when home internet is down, e.g. during a power cut. |
| **Server** | Receives alerts and the "still alive" heartbeat; forwards to the children. |

## 3. Battery basics

- Battery capacity is written in **mAh**, but what matters is energy in **Wh**:
  `Wh = mAh ÷ 1000 × 3.7` (3.7 V is the lithium cell voltage).
  Example: 10,000 mAh ≈ 37 Wh; 20,000 mAh ≈ 74 Wh.
- Runtime: **hours ≈ battery Wh × 0.7–0.8 ÷ load W**.
  The 0.7–0.8 factor covers conversion losses and not draining the battery to zero.
- Cheap power banks often overstate their mAh.

## 4. Power draw of each part (estimates)

| Part | Draw | Note / source |
|---|---|---|
| ESP32-S3 node, Wi-Fi always listening | about 0.5 W per node | Chip about 63–91 mA at 3.3 V (third-party figures); board losses added. Check Espressif datasheet. |
| Raspberry Pi 5 hub | about 2–3.5 W idle (Raspberry Pi's paper: 4–5 W) | Measured figures vary by power supply and setup. |
| 4G module | **unknown**, budget about 1–2 W average | Has short current peaks; supply must handle them. Must measure. |
| Sensing router (old router) | about 9–10 W | Typical figure; check the router's adapter label. |
| Bell | short bursts only | Negligible on average. |
| **Whole system** | **about 13–17 W** | Router is about 2/3 of the total. |

## 5. What happens when the power goes off (10-hour staged plan)

| Time after cut | Mode | What runs | Load |
|---|---|---|---|
| **0 h** | Alert | Send at once: "Power is out at Grandma's. SafeNest is on battery." | — |
| **0–2 h** | **Full protection** | Router + all nodes + hub + 4G | about 13–17 W |
| **2–6 h** | **Critical zones only** | Router + bathroom/bedroom node + hub + 4G; other nodes off | about 13.5–16 W |
| **6–10 h** | **Alerts and heartbeat only** | Hub + 4G; no sensing | about 4–6 W |
| **about 9 h** | Warning | "Battery low, about 1 hour left." | — |
| **about 10 h** | Shutdown | Last message: "SafeNest is off. Please check on Grandma." | — |
| **Any time power returns** | Recover | "Power is back, full protection restored." Battery recharges. | — |

### Messages the children receive

1. 0 h: "Power is out. Full protection for about 2 hours."
2. 2 h: "Saving battery: now watching only the bathroom and bedroom."
3. 6 h: "Room sensing is off, alerts only. Please arrange for someone to check in, or bring power."
4. About 9 h: "Battery low, about 1 hour left."
5. Shutdown: "SafeNest is off."
6. Power back: "Full protection restored."

In sections 4 to 9, "router" means the sensing router unless stated otherwise.

## 6. Battery sizing (sensing router as signal source)

Energy needed for the 10-hour plan:

| Stage | Energy |
|---|---|
| 0–2 h full | about 26–34 Wh |
| 2–6 h critical zones | about 54–64 Wh |
| 6–10 h alerts only | about 16–24 Wh |
| **Total** | **about 96–122 Wh used → about 120–175 Wh battery → about 32,000–47,000 mAh** |

Recommended split into **two batteries**, because the router runs on 12 V and the hub/nodes on 5 V:

| Battery | Powers | Size (estimate) |
|---|---|---|
| **A. 12 V mini DC UPS** | Router, about 6 h (stages 1–2) | about 75–86 Wh (about 20,000–23,000 mAh) |
| **B. 5 V UPS / power bank with true pass-through** | Hub + 4G + nodes, the full 10 h | about 50–85 Wh (about 13,000–24,000 mAh) |

When battery A runs out, the router stops, sensing ends on its own, and the hub moves to alerts-only. The hub detects this and tells the children.

**MVP / competition:** one 10,000 mAh power bank on the hub alone gives about 4–7 h of alerts and heartbeat. That is enough to demo "the system never goes silent when the power is cut", but not full sensing for long.

## 7. Design rules

1. **Switch stages by remaining battery %, not only the clock.** Old or cold batteries drain faster; the last warning must not come too late.
2. **Server watches the heartbeat.** If the hub goes silent (dead battery, 4G failure), the server alerts the children itself.
3. **A real lying-still alert always has top priority** during stages 1–2.
4. **No gap at switchover.** Many power banks cut output for a moment when wall power drops while charging, which reboots the hub. Use a real UPS board or a power bank with tested pass-through.
5. **Raspberry Pi 5 needs up to 5 A at 5 V.** Check the battery's rated output.
6. **Safety in an older person's home:** use protected cells or LiFePO4; no bare cells; send a low-battery warning.
7. **Alerts during a cut go through 4G**, because the home internet is off (unless the home router and modem also have a battery). The current firmware sends through the home internet; 4G is not built yet.

## 8. Option under consideration: ESP32 transmitter

**Not decided.** Recorded so the team can rethink it.

- An **ESP32 transmitter** is one extra ESP32 board whose only job is to send signals for the nodes to measure. It would replace the old router; the home router would stay for internet.
- Espressif's official **esp-csi** project supports this: `examples/get-started/csi_send` (sender) and `csi_recv` (receivers). The sender broadcasts ESP-NOW packets at 100 per second on channel 11 by default; one sender serves several receivers. ESP32-S3 is supported; ESP32-C6/C5 are recommended for better radio. Use external antennas; keep devices more than 1 m apart.
- Draw is about 0.5 W (estimate) instead of about 10 W, so the 10-hour plan would need only about 25,000–30,000 mAh.
- **Catch:** it should be used **all the time**, not only during a cut. Switching transmitter changes the signal pattern, so the learned routine would no longer match exactly when the family relies on it.
- Not yet proven to detect as well as the router; needs the comparison test in section 9.

## 9. Bench test (to replace estimates with real numbers)

1. Put a USB power meter (and a plug meter for the router) on each part; record real watts at idle and while sending alerts, especially the 4G module.
2. Unplug wall power: check the hub does not reboot at switchover, the "power out" alert arrives, and measure how long until it arrives.
3. Run the staged plan on real batteries; record actual hours per stage.
4. Check the server alerts the children when the hub goes silent.
5. (Optional, section 8) Same lying-still / empty-room scenarios with router vs ESP32 transmitter; compare hits and false alarms.

Results go into `so-lieu-dung-duoc.md` only after measurement.

## 10. Still unknown

- Real draw of the 4G module, Pi hub, and ESP32 nodes.
- Prices of mini UPS, power banks, 4G module in Vietnam.
- Actual outage statistics in Vietnam (only EVN's *target* of about 300 min/year was found, not the real figure).

## 11. Note for the interview answer A7

`phong-van-vong-2.md` A7 says the hub "broadcasts its own Wi-Fi in place of the router" during a cut. With the router kept, this no longer matches the design. Suggested wording: "When the power goes out, SafeNest alerts the family immediately via 4G, keeps full protection for about 2 hours on battery, then reduces step by step to alerts only, for about 10 hours in total, and warns before it shuts down. These durations are our design target; we will measure them."

## Sources

- ESP32-S3 current: [Deneyap docs](https://deneyapkart.org/en/docs/guc-tuketimi-esp32-s3), [Deneyap v2](https://docs.deneyapkart.org/en/Cards/Deneyap-Kart-v2/Power-Consumption-esp32-s3.md), [Espressif datasheet](https://documentation.espressif.com/esp32-s3_datasheet_en.html)
- Raspberry Pi 5: [raspberry.tips](https://raspberry.tips/en/faq/raspberry-pi-power-consumption-update-2026-all-models-compared), [Jeff Geerling](https://www.jeffgeerling.com/blog/2023/answering-some-questions-about-raspberry-pi-5/), [Raspberry Pi whitepaper](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-010139-WP-1-Use-case-specific%20thermal%20performance%20of%20Raspberry%20Pi%20SBCs.pdf)
- 4G module: [SIMCom SIM7600](https://en.simcom.com/product/SIM7600X.html) (no usable figure found)
- Router UPS: [CNX Software](https://www.cnx-software.com/2025/03/21/mini-ups-with-5v-9v-12v-dc-and-poe-output-could-be-useful-for-routers-security-cameras-sbcs-and-mini-pcs/), [EcoFlow](https://www.ecoflow.com/us/blog/diy-wifi-power-backup-mini-ups-router), [PowerShield](https://www.lsc.com.au/Documents/PowerShield_DCMini36_Brochure.pdf)
- ESP32 transmitter: [espressif/esp-csi](https://github.com/espressif/esp-csi)
- Outage target: [Báo Mới](https://baomoi.com/nhieu-giai-phap-van-hanh-he-thong-dien-tot-hon-c51081698.epi)
