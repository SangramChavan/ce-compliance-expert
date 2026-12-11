# Worked example 3 — ESP32 Wi-Fi/BLE sensor node (USB 5 V powered)

> **Illustrative example**. Status facts as verified in `references/` (Dec 2026).

## Input
"ESP32-C3 module based temperature sensor, powered from a USB phone charger, sends data to our cloud over Wi-Fi, configured with a phone app over BLE. Consumer and small-office use. The module is already CE certified so we're fine, right?"

## Answer (condensed)
**No — the module's RED evidence helps but does not make your product compliant.** You are the manufacturer of new radio equipment and must do your own RED assessment; module reports can be reused only within the module's stated integration conditions.

**B. Legislation**
- RED applies: 3(1)(a) safety (no LVD voltage floor under RED), 3(1)(b) EMC, 3(2) radio.
- RED 3(3)(d)(e)(f) applies now (internet-connected, processes personal data such as Wi-Fi credentials/account) — Delegated Regulation 2022/30, applicable since 1 Aug 2025; replaced by the CRA from 11 Dec 2027 [V].
- Common charger rules (Directive 2022/2380) **do not** cover a sensor node — the category list is phones, tablets, headphones etc. [V] — but if it has a rechargeable battery and falls in a listed category, re-check.
- GPSR (consumer), RoHS, WEEE, REACH; Batteries Reg. if a battery is added.

**C. Route** 3(3): EN 18031-1 and -2 (personal data) cited with restrictions (Decision 2025/138): if your app lets the user skip setting a password, or the password policy hits a restriction, Module A is not available → notified body (Module B+C or H).

**D. Standards** EN 300 328 V2.2.2; EN 301 489-1 + -17 V3.3.1; EN IEC 62368-1; EN 62479 (low-power RF exposure); EN 18031-1/-2:2024 (restrictions); EN IEC 63000.

**E. Design review focus** Module integration: antenna keep-out on all layers, module placed at board edge, ground pour per module guide, no switching regulator under the antenna; host firmware power table unchanged from module test configuration; USB input ESD; enclosure plastics.

**Cyber evidence checklist (EN 18031 mechanisms)** unique per-device or user-set password with strength rules; brute-force limits; signed OTA updates with rollback protection; TLS to cloud with certificate validation; secure storage of credentials (flash encryption on ESP32 enabled?); debug UART/JTAG disabled or protected in production; BLE pairing method; privacy: deletion of user data/reset; SBOM.

**G. Tests** RED radio partial test on the host (often conducted/radiated spurious and receiver blocking re-check); full RED EMC on product; safety; RF exposure; EN 18031 assessment (documentation heavy).

**H. Cost (heuristic)** India ₹6 L–₹18 L; EU €15k–€45k (+ NB €3k–€10k if restrictions apply); 2–5 months.

**K. Status** INFORMATION REQUIRED — need module MPN/FW, module RED certificate + test report + integration guide, PCB files, password/OTA design, app data flows.
