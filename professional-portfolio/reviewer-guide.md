# Review the portfolio

Start with a question you want the work to answer. Each example gives you an action and the result to look for.

| Review path | Start here | What you need |
| --- | --- | --- |
| Try a workflow in your browser | [Check fictional orders](#data-quality) or [follow a policy citation](#policy-and-governance) | Extract the ZIP and open `index.html`. Both editions run offline with bundled examples. |
| Read results on GitHub | [Inspect the demo outputs](evidence/reviewer-output-examples.md) or [compare inspection outcomes and facility risk](#analytics) | Open saved examples directly on GitHub. |
| Compare capacity and demand | [See the six-week backlog table](operations-intelligence-automation-platform.md#compare-the-backlog-scenarios) | Read the estimates on GitHub or [inspect the saved report](#operational-planning). |
| Check how savings are calculated | [Compare missing values with zero savings](account-analytics/README.md#which-spend-counts-toward-the-savings-rate) | Read the worked example on GitHub or run the browser demo locally. |
| Run an automation example | [Replay a fictional report](#reliable-automation) | Windows and Python 3.11 or newer. |

## Data quality

Open the [Data Contract Monitor Interactive Reviewer Edition](https://github.com/Jnapier2/data-contract-monitor/releases/download/reviewer-edition-v1.0.0/Data-Contract-Monitor-Interactive-Reviewer-Edition-1.0.0.zip). Extract the ZIP and open `index.html`. Run **Clean orders**, then **Missing and duplicate order IDs**. The second run identifies the affected rows. Try the freshness and privacy scenarios, then download the current report as JSON. [Data Contract Monitor case study](data-contract-monitor.md) · [Data Contract Monitor release notes and checksum](https://github.com/Jnapier2/data-contract-monitor/releases/tag/reviewer-edition-v1.0.0)

## Policy and governance

Open the [Policy Navigator Interactive Reviewer Edition](https://github.com/Jnapier2/policy-procedure-navigator/releases/download/reviewer-edition-v1.0.0/Policy-Navigator-Interactive-Reviewer-Edition-1.0.0.zip). Extract the ZIP and open `index.html`. Review **Who can review a vendor's security evidence?** as **Employee**, then as **Security reviewer**. Look for a withheld answer in the first review and a citation you can follow in the second. The **Administrator** scenario can download the current decision as JSON. [Policy Navigator case study](policy-procedure-navigator.md) · [Policy Navigator release notes and checksum](https://github.com/Jnapier2/policy-procedure-navigator/releases/tag/reviewer-edition-v1.0.0)

## Analytics

Read the [Chicago food inspections notebook and saved results](https://github.com/Jnapier2/chicago-food-inspections-analysis/blob/3c919b7e578069837de18d5537f1df0000ad1310/notebooks/chicago_food_inspections.ipynb). Compare inspection failures with facility risk by ZIP code. The two measures identify different areas for follow-up in the same historical extract. The [notebook setup and input snapshot](https://github.com/Jnapier2/chicago-food-inspections-analysis/tree/3c919b7e578069837de18d5537f1df0000ad1310) let you rerun the analysis.

For an interactive example, follow the [account analytics browser demo instructions](account-analytics/README.md#explore-the-demonstration). Change the data-quality filter and see how a genuine zero and missing savings affect the eligible calculation differently. The records are fictional.

## Operational planning

Open the [Operations Intelligence 0.4.1 offline report](https://github.com/Jnapier2/operations-intelligence-platform/releases/download/v0.4.1-reviewer-demo/Operations_Intelligence_0.4.1_Reviewer_Demo_docs.1.zip). Extract the ZIP and open `index.html`. Compare how changes in demand and capacity affect the backlog estimate for fictional service requests. [Operations Intelligence case study](operations-intelligence-automation-platform.md) · [Operations Intelligence release notes and checksum](https://github.com/Jnapier2/operations-intelligence-platform/releases/tag/v0.4.1-reviewer-demo)

## Reliable automation

Open the instructions for [Evidence Reconciliation on Windows](https://github.com/Jnapier2/automation-reliability-case-studies/blob/windows-demos-2026-11-28/demos/evidence-reconciliation/README.md). With Python 3.11 or newer, run `python -I -B .\review.py` in the extracted demo folder. Compare the output with `sample-events.json`. The first report for `sample-A` records 12 units. Repeating 12 is a duplicate. A later report of 15 requires review and leaves the accepted value at 12. [Windows demo downloads and checksums](https://github.com/Jnapier2/automation-reliability-case-studies/releases/tag/windows-demos-2026-11-28)

## Verify a download

Download the named reviewer ZIP and its SHA-256 sidecar from the release's **Assets** list. Compare the first value in the sidecar with the PowerShell output. For example, run this from the Data Contract Monitor download folder.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath '.\Data-Contract-Monitor-Interactive-Reviewer-Edition-1.0.0.zip'
```

The check compares file bytes with the published checksum. Each case study records the scope of its software verification and the terms for evaluation.

[Full program index](README.md) · [GitHub profile](../README.md)

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
