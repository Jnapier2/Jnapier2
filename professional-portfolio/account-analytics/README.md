# Account Analyst Portfolio Showcase

**A blank savings field and a recorded zero lead to different decisions.** An account manager needs to know which project to follow up on and which costs still belong in the savings rate.

I adapted a reporting workflow from my Excel portfolio into an offline browser demo. You can follow a project from its individual cost entries to the client total, see which amounts qualify and check the calculation before sharing a report.

**Public synthetic-data edition 1.0.2 · Source demonstration, not a production release.**

## Which spend counts toward the savings rate?

The rate divides savings by spend on complete records. These results come from the bundled 1.0.2 example. Amounts are fictional US dollars, and rates are rounded to one decimal place.

| Filters | All spend | Eligible spend | Savings | Rate |
| --- | ---: | ---: | ---: | ---: |
| All records | $165,500 | $147,500 | $17,750 | 12.0% |
| Client A, Review | $8,000 | $0 | Not available | Not available |
| Client B, Digital | $23,000 | $23,000 | $2,000 | 8.7% |

**Missing input.** In the Client A review, `DEMO-03` has no hard savings value. Its spend stays visible while the savings calculation waits for a complete record.

**Genuine zero.** In Client B’s digital work, `DEMO-05` contributes $9,000 of eligible spend and $0 of savings. Together with `DEMO-11`, that gives $2,000 divided by $23,000. Dropping the zero would overstate the rate.

[Check the calculation and fictional records](analytics.js) or follow the demo instructions below.

## What makes the design distinctive

Missing values are treated differently from genuine zeroes. Incomplete records remain visible in a review queue but are excluded from both savings and the eligible spend denominator. The summary, client comparison, chart, and record table share one calculation implementation, and client totals reconcile with the filtered results.

Reviewers can trace the total back to individual records and see which missing values need follow-up. All displayed outcomes use synthetic data.

## Explore the demonstration

[Download Account Analyst 1.0.2 (ZIP)](https://raw.githubusercontent.com/Jnapier2/Jnapier2/main/professional-portfolio/downloads/account-analyst-1.0.2.zip). Extract the files together and open `index.html` in a browser that permits local files. Keep `analytics.js` alongside it. The demo uses only its bundled fictional records and needs no installation or sign-in.

1. Choose **Missing input**. Client A has spend awaiting review. The missing value on `DEMO-03` leaves the rate unavailable.
2. Choose **Genuine zero**. Client B’s digital projects include `DEMO-05`. Its spend stays in the calculation. Compare the equation above the totals with the table below.
3. Choose **Reset filters** to reconcile all clients. Try **Print** in the browser to keep the filter selections with the calculation.

To inspect the source on GitHub, open [the page markup](index.html) or [the calculation module](analytics.js). Keep browser and endpoint protections enabled.

<details>
<summary>Demonstration rules, provenance, and evaluation limits</summary>

## Existing work and public adaptation

Existing Account Analyst Excel portfolio work inspired this demonstration of lookups, classification, aggregation, and data-quality review. Source-workbook layout and formula inventory are intentionally omitted.

This is a new browser adaptation of that workflow, **not a recovered version of the original workbook**. All twelve records, amounts, client labels, regions, and thresholds in this edition are invented. The original workbook, its financial figures, document metadata, and underlying business records are not distributed. The public results are not realized savings, client results, or a forecast.

## Calculation contract

| Rule | Public demonstration behavior |
| --- | --- |
| Client lookup | Each bundled client maps to one region; unknown values are rejected |
| Low spend | Spend is at or below the type-specific synthetic threshold |
| Missing inputs | A missing hard or soft savings value creates a Review record; a genuine zero stays valid |
| Complete-record reporting | Incomplete rows stay visible and contribute neither savings nor eligible spend. Savings show as unavailable when no complete records match |
| Savings rate | Sum of eligible savings divided by eligible spend; no eligible spend returns Not available |
| Reconciliation | Client totals reconcile to the filtered records and summary |

Complete-record reporting is an explicit rule of this public adaptation, not a claim that the original workbook used the same exclusion rule.

## Verification and limitations

From the repository root, run `node --test tests/test_account_analytics.cjs` with Node.js 22 or later. Behavioral checks cover totals, missing versus zero, thresholds, invalid input, filters, immutability, and reconciliation. Repository workflows provide dated test and browser-smoke results; this description is not a substitute for those results.

Physical Windows, Norton, other browsers, formal assistive-technology testing, and production use are not qualified by the calculation tests. No hosted website deployment is claimed.

The page has no data ingestion, account access, persistent storage, external service integration, or payment functionality. No real business files should be added to this demonstration folder.

## Dependencies, rights, and recovery

The page uses browser HTML/CSS/JavaScript with no bundled third-party code. To recover the demonstration, reload its bundled files or restore this folder from a reviewed Git revision. [Repository rights](../../LICENSE.md) apply; public visibility does not create an open-source license. The original private workbook is unchanged.

</details>

[Professional Portfolio](../README.md)

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
