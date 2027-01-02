# Data Governance & Lineage Portal

A change to a shared metric can leave two teams using the same name for different numbers. I built this catalog to help analysts trace a definition to the reports that use it and give data stewards a clear point of approval.

**Public case study; proprietary implementation.** The walkthrough uses fictional records and can be reviewed here on GitHub.

## Who can change Active Customers?

An analyst proposes shortening the activity window from **60 days to 45 days**. Before deciding, a steward needs to know which reporting teams would have to review the change.

The catalog traced **Active Customers** to the **Customer Health Report**, the **Retention Risk Report** and the **Executive Growth Dashboard**. That gives the steward a concrete review list. Each owner can then ask whether readers will still be able to compare the next period with the previous one.

| Action in the example | Result | Catalog definition |
| --- | --- | --- |
| A consumer tries to submit the change | The portal denies the request. | 60 days |
| An analyst submits the proposal | The request waits for review. | 60 days |
| A steward approves the request | The catalog adopts the new wording. | 45 days |

**Why the timing matters.** An analyst can put a change up for discussion without changing the definition that other teams still rely on.

In a synthetic Windows test of version **0.3.2** on January 2, 2027, I compared the catalog entry before submission, while the request was pending and after approval. The test exercised demo roles. It did not recalculate customer counts or refresh the reports.

## How the catalog supports review

A reviewer can follow a business term to its owner, source fields, quality checks and dependent reports. Keeping freshness and policy information alongside the definition helps the reviewer judge whether the underlying data fits the decision.

A separate preview tested what would happen if an email field were removed. The portal rated the proposed removal as critical. A second inspection confirmed that the original fields were still in place.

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

The table records the original v0.3.0 qualification. The application, source and operational records remain private.

## Newer Windows verification

Version **0.3.2** adds a fallback for systems without the configured local time-zone data. On November 14, 2026, the Windows verification launcher completed. A separate fixture confirmed that timestamps explicitly use UTC when local time-zone data is unavailable. This keeps diagnostic timestamps interpretable on a clean Windows setup.

## Evidence boundary

The Windows checks used fictional data and local demo roles. Production deployment, enterprise authentication and high availability remain outside their scope.

</details>

[Program index](README.md) · [Reviewer guide](reviewer-guide.md) · [GitHub profile](../README.md)

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
