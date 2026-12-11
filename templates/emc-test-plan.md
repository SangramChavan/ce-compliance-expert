# EMC test plan — [product, revision]

Standards (edition, OJ status + date checked): [e.g. EN IEC 61000-6-2:yyyy / EN IEC 61000-6-4:yyyy, or product-family standard]
Environment / class: [residential Class B / industrial Class A] · Lab: [name, accreditation number and scope — verify]

## Equipment under test (EUT)
| Item | Detail |
|---|---|
| Configuration(s) tested | |
| Firmware / operating modes exercised | |
| Ports and cables (type, length, shielded?) | |
| Support/auxiliary equipment | |
| Monitoring method during immunity | |

## Performance criteria (agree before testing)
| Criterion | Definition for this product (what counts as normal operation / acceptable degradation) |
|---|---|
| A | |
| B | |
| C | |

## Test matrix (10 fields per test)
Levels and limits: take from the standard edition (do not fill from memory).

| # | Test | Basic standard | Port / setup | Level / limit (from standard, clause) | Performance criterion | Internal / pre-compliance / accredited | Equipment / facility | Pass criteria / acceptance | Risk & mitigation if fail |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Conducted emission | CISPR 16-x / product std | AC/DC mains | | — | | LISN, receiver | below limit with margin [x dB internal target] | |
| 2 | Radiated emission | | enclosure | | — | | chamber/OATS | | |
| 3 | Harmonics | EN IEC 61000-3-2 | AC mains | | — | | | | |
| 4 | Flicker | EN 61000-3-3 | AC mains | | — | | | | |
| 5 | ESD | EN 61000-4-2 | enclosure | | | | ESD gun | | |
| 6 | Radiated RF immunity | EN IEC 61000-4-3 | enclosure | | | | | | |
| 7 | EFT/burst | EN 61000-4-4 | power, signal | | | | | | |
| 8 | Surge | EN 61000-4-5 | power, long signal | | | | | | |
| 9 | Conducted RF immunity | EN 61000-4-6 | power, signal | | | | | | |
| 10 | Power-frequency magnetic field | EN 61000-4-8 | enclosure | | | | | | |
| 11 | Dips and interruptions | EN IEC 61000-4-11 / -4-29 | AC / DC | | | | | | |

## Schedule and samples
Samples: [n] (one for testing, one spare, one modified for debugging). Duration estimate: … Re-test allowance: …
