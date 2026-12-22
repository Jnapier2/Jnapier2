# Sample outputs from the reviewer editions

See what each demo returns before downloading it. These saved JSON outputs come from the published **Interactive Reviewer Edition 1.0.0** releases and use fictional examples.

## Data Contract Monitor

The **Missing and duplicate order IDs** example fails two rules. It points to row 3 for the missing ID and rows 1 and 2 for the duplicate. The clean example passes. The report records the rule, severity, and affected rows without copying raw input values.

[Read the order validation report (JSON)](data-contract-monitor-key-errors-report.json) · [Data Contract Monitor case study](../data-contract-monitor.md) · [Data Contract Monitor reviewer release](https://github.com/Jnapier2/data-contract-monitor/releases/tag/reviewer-edition-v1.0.0)

## Policy Navigator

For **Who can review a vendor's security evidence?**, the Employee scenario withholds the answer. The Security reviewer and Administrator scenarios return a cited answer. The saved Administrator decision cites *Vendor Evidence Handling*, version 2.0, section 3. The roles illustrate a workflow with fictional policies.

[Read the Administrator decision (JSON)](policy-navigator-reviewer-report.json) · [Policy Navigator case study](../policy-procedure-navigator.md) · [Policy Navigator reviewer release](https://github.com/Jnapier2/policy-procedure-navigator/releases/tag/reviewer-edition-v1.0.0)

## More decisions to inspect

- **Production finance.** [Can the producer book another voice-over session?](../media-production-governance.md) See how a campaign can stay within budget while localization runs over estimate.
- **Digital curation.** [Should these catalog entries be merged?](../reviewer-guide.md#digital-asset-governance) Check what a shared filename tells you about two records with different source histories.
- **Analytics.** [Which spend counts toward the savings rate?](../account-analytics/README.md#which-spend-counts-toward-the-savings-rate) Compare an incomplete record with a complete record that has zero savings.
- **Operations.** [Would more capacity clear the backlog?](../operations-intelligence-automation-platform.md#compare-the-backlog-scenarios) Compare a six-week estimate with its planning range before committing to a target.

[Back to the reviewer guide](../reviewer-guide.md)

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
