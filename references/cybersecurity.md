# Cybersecurity: RED delegated act and Cyber Resilience Act

Verified dates in `eu-legislation.md` and `regulatory-sources.md` (checked Dec 2026).

## 1. Which regime applies when
| Product | Until 10 Dec 2027 | From 11 Dec 2027 |
|---|---|---|
| Internet-connected radio equipment, radio toys, wearables, childcare radio products | RED Art. 3(3)(d)(e)(f) via Del. Reg. 2022/30 (applies since 1 Aug 2025) | CRA essential requirements (Del. Reg. 2022/30 repealed by 2026/339) |
| Non-radio products with digital elements (e.g. Ethernet-only PLC, USB device with software) | No CE cyber requirement (GPSR/other law may still bite) | CRA |
| CRA reporting of actively exploited vulnerabilities and severe incidents | — | from 11 Sep 2026 already for products on the market [V] |

CRA exclusions [K — verify]: medical devices (MDR/IVDR), vehicles (type-approval), aviation, marine equipment, certain defence/national security products, products already covered by equivalent sectoral rules.

## 2. RED EN 18031 checks (engineering view)
Mechanisms the standards assess (names only): access control, authentication (no universal default passwords; password strength; brute-force protection), secure update, secure storage, secure communication, resilience, network monitoring (for network equipment), traffic control, logging, deletion of personal data, user notification, confidentiality of sensitive data. Each mechanism has decision trees; restrictions cited in Decision 2025/138 remove presumption where e.g. the user may choose not to set a password.

Evidence a reviewer needs: product architecture and assets list, interfaces (Wi-Fi/BLE/cloud/app/USB/debug), threat model, firmware update process (signing, rollback), default credentials policy, data stored and its protection, debug port status in production (JTAG/SWD/UART locked?), third-party components/SBOM.

## 3. CRA in short [V dates; K content]
- Classes: default (self-assessment), important class I (self-assessment only with full harmonised standards/common specs/certification), important class II (third party), critical (EU certification where required).
- Manufacturer obligations: security by design per Annex I, vulnerability handling (SBOM, coordinated disclosure, security updates for the support period — at least five years unless expected use is shorter), technical documentation, CE marking, reporting obligations to ENISA/CSIRT.
- Harmonised standards for CRA are under preparation; check OJ before claiming presumption.

## 4. For an Indian EMS/OEM like an industrial controller maker
- An Ethernet/Modbus-TCP controller with no radio: no CE cyber requirement until 11 Dec 2027, then CRA (likely default category; check Annex III/IV lists for industrial products such as PLCs — some industrial control items may be listed) [U — read the annexes before classifying].
- An ESP32 product: RED cyber applies now if internet-connected.
