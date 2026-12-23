# Operations Intelligence & Automation Platform

**Connect operational measures with explainable findings and measurable next steps.**

Operations Intelligence & Automation Platform turns service-request data into validated measures, operational findings, and controlled follow-through. It helps reviewers examine what changed, which data supports the finding, what may have contributed, and how a proposed improvement would be assessed.

[Download the 0.4.1 offline demo](https://github.com/Jnapier2/operations-intelligence-platform/releases/download/v0.4.1-reviewer-demo/Operations_Intelligence_0.4.1_Reviewer_Demo_docs.1.zip) · [Demo release notes and checksum](https://github.com/Jnapier2/operations-intelligence-platform/releases/tag/v0.4.1-reviewer-demo) · [0.3.1 setup and SQLite check](https://github.com/Jnapier2/operations-intelligence-platform#governed-local-mode)

## Compare the backlog scenarios

How much work could remain open after six weeks? The ZIP contains saved reports. Open `index.html` after extraction to compare the scenarios and inspect the assumptions. The November 14, 2026 demonstration used fictional service requests. The two alternatives change demand or capacity one at a time.

| Scenario | Estimated open requests | 80% planning interval |
| --- | ---: | ---: |
| Baseline | 71.0 | 35.4 to 106.6 |
| Demand up 10% | 118.1 | 82.5 to 153.7 |
| Capacity up 10% | 27.3 | 0.0 to 62.9 |

Higher demand leaves the largest estimated backlog. More capacity brings the estimate below the starting backlog of 37 requests. The capacity range still extends above 37, so the example gives a manager a reason to check actual completions before promising a reduction.

**Check the figures.** Extract the 0.4.1 ZIP and open `index.html`. Compare the workload summary with `scenarios.html` and the `scenarios` entries in `evidence.json`. The table shows the saved estimates to one decimal place. These are planning scenarios for a fictional workload. The separately runnable application uses the 0.3.1 setup instructions.

## Source application capabilities

Data-contract checks hold back blocking defects before measures are calculated. The platform examines service performance, backlog, timeliness, quality, and process variants. Scenario planning makes assumptions, uncertainty, and capacity constraints visible, while before-and-after measures support follow-up on proposed actions.

## What makes the design distinctive

The project connects data quality, analysis, and follow-through rather than presenting them as disconnected reports. Explanations rank possible contributing factors without confusing association with causation. Process analysis does not invent missing timestamps, and scenario evaluation includes a held-out backtest rather than relying only on the data used to develop the scenario.

## Why it is useful

Operations managers and analysts can explore where work is accumulating, compare possible responses, and define how a change should be evaluated. The demonstration makes the reasoning behind a recommendation inspectable instead of asking reviewers to accept an unexplained alert or score.

<details>
<summary>Version-specific evidence and evaluation limits</summary>

## Verification

Version 0.3.1 (`OIAP-0.3.1-20260831-FIELDLOG1`) passed 33/33 application tests, 32/32 platform checks, 5/5 launcher-contract checks, 40/40 HTTP smoke checks, and 46/46 release-identity checks. A fresh public clone passed the release gate. The [Windows release gate](https://github.com/Jnapier2/operations-intelligence-platform/actions/runs/33490416294) records those historical checks against the [inspected 0.3.1 source snapshot](https://github.com/Jnapier2/operations-intelligence-platform/tree/de200badc17dbae19e020f1e699d1fb062128355). The [source walkthrough](https://github.com/Jnapier2/operations-intelligence-platform/blob/de200badc17dbae19e020f1e699d1fb062128355/docs/RECRUITER_DEMO_SCRIPT.md) describes that edition.

The demonstration uses synthetic data and does not establish production authentication or deployment. Optional external analysis is disabled by default and is limited to deliberately approved aggregate evidence. Observational findings do not prove causation. The repository's portfolio review license applies.

</details>

[Program index](README.md) · [Reviewer guide](reviewer-guide.md) · [GitHub profile](../README.md)

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
