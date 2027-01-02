# Data Contract Monitor

**Turn data-quality expectations into checks people can understand and act on.**

Data Contract Monitor helps teams identify unreliable data before it reaches a report, model, or operating process. It translates readable business expectations into repeatable checks for schema changes, invalid values, stale records, duplicate keys, broken references, and unreviewed sensitive fields.

Start with the [Public Edition 0.4.1 ZIP](https://github.com/Jnapier2/data-contract-monitor/releases/download/public-edition-v0.4.1/Data-Contract-Monitor-Public-Edition-0.4.1.zip) · [Release notes and checksum](https://github.com/Jnapier2/data-contract-monitor/releases/tag/public-edition-v0.4.1)

Extract the ZIP and open `index.html`. Run **Missing and duplicate order IDs**, then choose **Correct sample and recheck**. Review the rules that cleared and download the result without the raw order values. You can also [compare the four outcomes](evidence/reviewer-output-examples.md#data-contract-monitor) or [read a saved validation report (JSON)](evidence/data-contract-monitor-key-errors-report.json).

[Captured 0.4.1 reports](https://github.com/Jnapier2/data-contract-monitor/releases/download/v0.4.1-reviewer-demo/Data_Contract_Monitor_0.4.1_Reviewer_Demo_docs.1.zip) · [Demo release notes and checksum](https://github.com/Jnapier2/data-contract-monitor/releases/tag/v0.4.1-reviewer-demo) · [Historical 0.3.4 release record](https://github.com/Jnapier2/data-contract-monitor/releases/tag/v0.3.4)

The separate report ZIP preserves the November 14, 2026 results for a wider contract. The Public Edition also includes these records. Filter the failing run by severity to see how a missing value can trigger more than one rule.

Use the interactive edition for hands-on portfolio review. The historical v0.3.4 source and application ZIP have dependency pins affected by published advisories. [Archived release and dependency guidance](https://github.com/Jnapier2/data-contract-monitor#inspect-validation-evidence)

## What you can run

The Public Edition runs offline with bundled fictional orders. Try the stale order to see how a one-second correction brings it to the 48-hour limit. Changes stay in the current tab. The demo does not accept file uploads.

## Historical application capabilities

The 0.3.4 application validates CSV, Excel, JSON, and JSON Lines inputs against an explicit contract, with optional Parquet support. Reviewers can examine required fields, types, ranges, patterns, allowed values, uniqueness, freshness, aggregate reconciliation, and reference existence. Results are available in readable reports and structured formats for further analysis.

## What makes the design distinctive

In the application, the same contract and result model support different review interfaces, keeping the meaning of a check consistent. Exact and bounded streaming profiles make it clear when a result is complete and when an approximation is intentional. The emphasis is not simply on finding an error, but on explaining which expectation failed and leaving evidence that can be reviewed.

## Why it is useful

Analysts, data stewards, and operations teams can make data acceptance criteria explicit, repeat checks across incoming files, and investigate quality problems before relying on the affected information. The project demonstrates how business rules become executable controls without making those rules inaccessible to reviewers.

<details>
<summary>Version-specific evidence and evaluation limits</summary>

## Release qualification record

| Item | Recorded state |
| --- | --- |
| Version | 0.3.4 historical public evaluation release |
| Build | `DCM-0.3.4-B20260901-SECURITY1` |
| Automated suite | 71 tests passed on the prepared Windows source tree |
| Release identity | 145/145 files managed by the public repository manifest verified |
| Distribution | ZIP, checksum, and verification receipt available with the release |
| License | Apache-2.0 |

These are published historical qualification results, not a new test run. See [repository checks](https://github.com/Jnapier2/data-contract-monitor/actions) for dated, commit-specific results.

## Evidence boundary

Historical v0.1.2 synthetic measurements remain available in the [benchmark review](evidence/data-contract-monitor-benchmark-review.json). They are retained as regression context, not presented as v0.3.4 throughput or a production service-level promise. Performance depends on the environment, file format, dataset, and rules evaluated.

This is evaluation software, not a production certification, distributed processing service, or data-loss-prevention guarantee. Included examples are synthetic.

</details>

[Program index](README.md) · [Reviewer guide](reviewer-guide.md) · [GitHub profile](../README.md)

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
