# Keylime Monitoring Dashboard — Specifications

Formal requirements and design documents for the
[Keylime Monitoring Dashboard](https://github.com/keylime-webtool) project.

## Documents

| Document | Description |
|----------|-------------|
| [SRS-Keylime-Monitoring-Tool.md](SRS-Keylime-Monitoring-Tool.md) | Software Requirements Specification — 115 functional, 30 non-functional, and 29 security requirements (174 active) with Gherkin acceptance criteria. Section 7 cross-references the companion SDD, where implementation refinements (IR-001–IR-025) that emerged during development are documented. |
| [SDD-Keylime-Monitoring-Tool.md](SDD-Keylime-Monitoring-Tool.md) | Software Design Description (IEEE 1016-2009) — architecture, component decomposition, data models, API contracts, interaction patterns, state machines, and deployment topology. Section 6 is the SRS traceability matrix and records a per-requirement implementation `Status`. |
| [scripts/implementation_status.py](scripts/implementation_status.py) | Status-of-Implementation reporter — enumerates the SDD §6 `Status` values and computes a weighted implementation percentage (see below). |

## Methodology

These specifications follow **Spec-Driven Development (SDD)**:

1. Requirements are written first using RFC 2119 keywords (MUST, SHALL, SHOULD, MAY)
2. Each requirement includes Gherkin `Given/When/Then` acceptance criteria
3. Requirements are tagged: `FR-NNN` (functional), `NFR-NNN` (non-functional), `SR-NNN` (security)
4. Implementation refinements are documented in the companion SDD and cross-referenced from SRS Section 7

## Implementation Status

SDD Section 6 records an implementation `Status` per requirement (`Implemented`, `Partial`, `Not implemented`, `Removed`; semantics defined at the head of Section 6). Update the `Status` whenever a requirement's implementation state changes.

To enumerate the Status of Implementation and compute a weighted percentage, run:

```bash
./scripts/implementation_status.py            # per-category and overall table
./scripts/implementation_status.py --json     # machine-readable output
./scripts/implementation_status.py --partial-weight 0.5   # Partial credit (default)
```

The weighted score credits `Implemented` as 1.0, `Partial` as the `--partial-weight` value (0.5 by default), and `Not implemented` as 0; `Removed` rows are excluded. Percentages are reported over both the requirements covered by a Section 6 row and the full active SRS inventory (requirements without a Section 6 row count as `Not implemented` in the latter).

## License

This work is licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
