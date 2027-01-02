# Sample outputs from the Public Editions

See what each demo returns before downloading it. The examples come from Data Contract Monitor **0.4.1** and Policy Navigator **0.4.1**. Both Public Editions run offline with fictional records.

## Data Contract Monitor

**Can these orders go into a report?** Run each sample in the [order validation demo](../reviewer-guide.md#data-quality). A failed rule points to a specific correction. A warning asks the reviewer to make a judgment about the data.

| Sample | Result | What to check |
| --- | --- | --- |
| Clean orders | Passed | No rule flagged a row in this sample. |
| Missing and duplicate order IDs | Failed | Row 3 has no ID. Rows 1 and 2 share one. Check the source before counting orders. |
| Order outside the freshness window | Failed | The sample uses a fixed reference time. Check which order is more than 48 hours old. |
| Unexpected contact field | Needs review | The sample contract does not include the email field. Confirm whether it belongs in the report. |

The saved report below records the two ID errors by rule, severity and row number. It omits the raw order values. Choose **Correct sample and recheck** in the demo to see both rule IDs move into the corrected report’s `resolvedRules` list.

[Read the order validation report (JSON)](data-contract-monitor-key-errors-report.json) · [Data Contract Monitor case study](../data-contract-monitor.md) · [Data Contract Monitor Public Edition release](https://github.com/Jnapier2/data-contract-monitor/releases/tag/public-edition-v0.4.1)

## Policy Navigator

**Who can review a vendor’s security evidence?** In the [policy citation demo](../reviewer-guide.md#policy-and-governance), keep this question selected and change the role. The fictional policies illustrate separate controls for viewing an answer and exporting a decision.

| Selected role | Answer | Decision export |
| --- | --- | --- |
| Employee | Withheld, with no citations | Unavailable |
| Security reviewer | Answered with a citation | Unavailable |
| Administrator | Answered with a citation | Available |

The saved Administrator decision cites *Vendor Evidence Handling*, version 2.0, section 3. Now ask **How long must vendor evidence be retained?** Even the Administrator gets **Needs review**. A role can grant access, but the documents still have to support the answer.

[Read the Administrator decision (JSON)](policy-navigator-reviewer-report.json) · [Policy Navigator case study](../policy-procedure-navigator.md) · [Policy Navigator Public Edition release](https://github.com/Jnapier2/policy-procedure-navigator/releases/tag/public-edition-v0.4.1)

## More decisions to inspect

- **Production finance.** [Can the producer book another voice-over session?](../media-production-governance.md) See how a campaign can stay within budget while localization runs over estimate.
- **Digital curation.** [Should these catalog entries be merged?](../reviewer-guide.md#digital-asset-governance) Check what a shared filename tells you about two records with different source histories.
- **Analytics.** [Which spend counts toward the savings rate?](../account-analytics/README.md#which-spend-counts-toward-the-savings-rate) Compare an incomplete record with a complete record that has zero savings.
- **Automation.** [Should a repeated report change the total?](../reviewer-guide.md#reliable-automation) Follow a duplicate and a conflicting update through the same review.
- **Operations.** [Would more capacity clear the backlog?](../operations-intelligence-automation-platform.md#compare-the-backlog-scenarios) Compare a six-week estimate with its planning range before committing to a target.

[Back to the reviewer guide](../reviewer-guide.md)

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
