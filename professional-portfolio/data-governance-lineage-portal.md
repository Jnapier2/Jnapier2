# Data Governance & Lineage Portal

**Make data meaning, accountability, and change impact easy to navigate.**

Data Governance & Lineage Portal connects business definitions, technical metadata, ownership, lineage, and quality evidence in one catalog. It helps reviewers answer practical questions: What does this data mean? Who is responsible for it? What supports its use? What could a proposed change affect?

**Public case study; proprietary implementation.**

## What it demonstrates

The catalog links business terms with datasets, columns, reports, policies, quality checks, and accountable owners. Search connects business language with technical assets, while upstream and downstream lineage shows how information moves and where dependencies exist. Change proposals make affected assets visible before an approval decision.

## What makes the design distinctive

Governance is treated as a connected set of records rather than separate glossaries, inventories, and diagrams. A reviewer can follow a business term to its owner, underlying fields, quality evidence, dependent reports, and open change activity. Trust summaries keep ownership, freshness, quality, and policy context visible together instead of reducing trust to an unexplained label.

## Why it is useful

The design supports data discovery, stewardship, and impact review. It gives business and technical reviewers a shared context for discussing the same asset and helps them examine a change without reconstructing its dependencies by hand. Synthetic examples illustrate the experience without exposing production metadata.

<details>
<summary>Version-specific evidence and availability</summary>

## Recorded verification

| Item | Recorded state |
| --- | --- |
| Version | 0.3.0 |
| Windows status | Windows operation confirmed for this version during the recorded field check |
| Automated suite | 84/84 source tests passed |
| Release identity | 140/140 managed files verified before and after testing |
| Diagnostic checks | Doctor 10/10 passed with no advisories |
| Publication model | Public case study; proprietary implementation |

These are prior v0.3.0 qualification results, not a new runtime assessment. The public deliverable is this case study; source, operational records, and executable distribution remain private.

## Newer Windows verification

Version **0.3.2** adds a fallback for systems without the configured local time-zone data. On November 14, 2026, the Windows verification launcher completed. A separate fixture confirmed that timestamps explicitly use UTC when local time-zone data is unavailable. This keeps diagnostic timestamps interpretable on a clean Windows setup. The check covered the verification action. The table above describes the earlier 0.3.0 save state.

## Evidence boundary

The case study does not claim production deployment, enterprise authentication, or high availability. It describes the design and previously verified behavior without distributing private catalog records or implementation details.

</details>

[Program index](README.md) · [Reviewer guide](reviewer-guide.md) · [GitHub profile](../README.md)

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
