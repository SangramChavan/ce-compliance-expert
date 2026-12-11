| ID | Severity | Location | Observation | Recommendation | Confidence |
|---|---|---|---|---|---|
| BOM-001 | Informational | J1 | safety: mains connector / terminal: Phoenix Contact 1715734. Certification and ratings not verified by this script. | Rated voltage/current, insulation, wire range; often needs component certification. | Requires inspection |
| BOM-002 | High | F1 | No manufacturer part number for T2A (safety: mains fuse / protection). | Specify an exact manufacturer and part number; for safety-critical parts also record the certificate (body, number, standard). | Verified |
| BOM-003 | Informational | RV1 | safety: varistor / surge: TDK B72210S0271K101. Certification and ratings not verified by this script. | Rating and certification (e.g. IEC 61051) and its behaviour in fault tests. | Requires inspection |
| BOM-004 | High | T1 | No manufacturer part number for EE16 flyback (safety: transformer / isolation). | Specify an exact manufacturer and part number; for safety-critical parts also record the certificate (body, number, standard). | Verified |
| BOM-005 | Informational | U3 | safety: optocoupler / isolator: Sharp PC817X1NSZ9F. Certification and ratings not verified by this script. | Certified reinforced/basic insulation rating (e.g. IEC 60747-5-5 / IEC 62368-1 Annex) matching the barrier. | Requires inspection |
| BOM-006 | Low | L1 | No manufacturer part number for 33uH. | Specify an exact manufacturer and part number. | Verified |
| BOM-007 | Low | C2 | No manufacturer part number for 100nF. | Specify an exact manufacturer and part number. | Verified |
| BOM-008 | Informational | U2 | RF: radio module / transceiver: Espressif ESP32-S3-WROOM-1-N8R8. Certification and ratings not verified by this script. | Module certificates/test reports, antenna and integration conditions; RED applies to the end product. | Requires inspection |
| BOM-009 | Medium | Y1 | No manufacturer part number for 8MHz (timing: crystal / oscillator). | Specify an exact manufacturer and part number. | Verified |
| BOM-010 | High | C3 | No manufacturer part number for 2.2nF Y1 (safety: Y capacitor). | Specify an exact manufacturer and part number; for safety-critical parts also record the certificate (body, number, standard). | Verified |
| BOM-011 | Medium | C3 | C3 is in the BOM but not on the board data. | Confirm the BOM revision matches the PCB revision; remove or place the part. | Verified |

## Material compliance register

| Designators | Manufacturer | MPN | Classes | RoHS/REACH status |
|---|---|---|---|---|
| J1 | Phoenix Contact | 1715734 | safety: mains connector / terminal | Supplier declaration required |
| F1 |  | (missing) | safety: mains fuse / protection | Supplier declaration required |
| RV1 | TDK | B72210S0271K101 | safety: varistor / surge | Supplier declaration required |
| BR1 | onsemi | MB6S |  | Supplier declaration required |
| T1 |  | (missing) | safety: transformer / isolation | Supplier declaration required |
| U3 | Sharp | PC817X1NSZ9F | safety: optocoupler / isolator | Supplier declaration required |
| U1 | Texas Instruments | LM2596S-5.0/NOPB |  | Supplier declaration required |
| L1 |  | (missing) |  | Supplier declaration required |
| C1 | Panasonic | EEU-FR1V471 |  | Supplier declaration required |
| C2 |  | (missing) |  | Supplier declaration required |
| U2 | Espressif | ESP32-S3-WROOM-1-N8R8 | RF: radio module / transceiver | Supplier declaration required |
| Y1 |  | (missing) | timing: crystal / oscillator | Supplier declaration required |
| J2 | GCT | USB4105-GF-A |  | Supplier declaration required |
| D1 | STMicroelectronics | USBLC6-2SC6 | EMC: transient protection | Supplier declaration required |
| C3 |  | (missing) | safety: Y capacitor | Supplier declaration required |
