| ID | Severity | Category | Location | Observation | Recommendation | Confidence |
|---|---|---|---|---|---|---|
| SCH-001 | Medium | electrical-design-rule | component=J1 | Connector J1 (24VDC_IN) has unconnected pin(s): 2. | Confirm the pin is intentionally unused; a missing return/ground connection is a common wiring error. | Verified |
| SCH-002 | Medium | emc-recommendation | component=J1, net=/VIN_24V | Net /VIN_24V at connector J1 has no protection-class part directly on it; none found one series element away either. | Decide per port whether ESD/EFT/surge protection and overcurrent protection are needed (depends on port type, cable length and environment); document the decision. | Probable |
| SCH-003 | Low | documentation | component=R1 | R1 (0R 2512) has no manufacturer part number field. | Add an MPN (and manufacturer) field to every BOM part, at least to safety-, EMC- and RF-relevant parts. | Verified |
