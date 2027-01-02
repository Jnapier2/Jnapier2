# Review the portfolio

Choose a question below. For a direct comparison of interactive demos and saved reports, [check the edition guide](../PROJECT_FRAMEWORK.md#choose-an-edition).

| Review path | Start here | What you need |
| --- | --- | --- |
| Review a media production budget | [Trace the voice-over overrun](media-production-governance.md) or [reconcile a dubbing invoice](media-production-governance.md#reconcile-a-dubbing-invoice) | Read the [report](evidence/media-production-governance.pdf) on GitHub or try both scenarios in the [Excel workbook](evidence/media-production-budget.xlsx?raw=true). |
| Decide which catalog record needs review | [Compare two files with the same name](#digital-asset-governance) | Inspect the example on GitHub. Python is optional. |
| Check recovery decisions | [Does a restart close an incident?](evidence/recovery-decisions.md#does-a-restart-close-an-incident) or [what happens to a missing image?](evidence/recovery-decisions.md#what-if-an-image-goes-missing) | [Try Recovery Review 1.0.0 (ZIP)](https://raw.githubusercontent.com/Jnapier2/Jnapier2/main/professional-portfolio/downloads/recovery-review-1.0.0.zip) or read the [saved results](evidence/recovery-examples.json). |
| Review a proposed metric change | [Who can change Active Customers?](data-governance-lineage-portal.md#who-can-change-active-customers) | Compare the request and approval on GitHub. |
| Trace a vendor request | [Follow a case through approval](#case-management) | Read the workflow walkthrough on GitHub. |
| Try a workflow in your browser | [Check fictional orders](#data-quality) or [follow a policy citation](#policy-and-governance) | Extract the ZIP and open `index.html`. Both editions run offline with bundled examples. |
| Read results on GitHub | [Inspect the demo outputs](evidence/reviewer-output-examples.md) or [compare inspection outcomes and facility risk](#analytics) | Open saved examples directly on GitHub. |
| Compare capacity and demand | [Compare the six-week estimates and ranges](operations-intelligence-automation-platform.md#compare-the-backlog-scenarios) | Check which range stays above the starting backlog or [inspect the saved report](#operational-planning). |
| Check how savings are calculated | [Compare missing values with zero savings](account-analytics/README.md#which-spend-counts-toward-the-savings-rate) | Read the example on GitHub or [download Account Analyst (ZIP)](https://raw.githubusercontent.com/Jnapier2/Jnapier2/main/professional-portfolio/downloads/account-analyst-1.0.2.zip), extract it and open `index.html`. |
| Check an automation safeguard | [Inspect an update and rerun](configuration-change-review.md#review-a-newer-update-run) or [replay a fictional report](#reliable-automation) | Read the saved results on GitHub. The separate replay uses Windows and Python 3.11 or newer. |

## Digital asset governance

**Two records share a filename. Would you merge them?** In the [fictional catalog](https://github.com/Jnapier2/digital-asset-governance-case-study/blob/c9f26f2a42df2e99c5612e1f5ee04a0a7bf4e660/tests/fixtures/synthetic_catalog.csv), both entries are called `Asset Taxonomy.csv`. One came from a department share and the other from an archive import.

| Record | Provenance | Checksum | Review priority |
| --- | --- | --- | --- |
| ASSET-003 | Verified | Present | Medium |
| ASSET-004 | Unknown | Missing | High |

**Check the archive import first.** Its source history needs confirmation, its confidence is low, and there is no checksum to compare. Keep both records while you verify the imported file. A shared name alone cannot establish that the contents match.

The [Digital Asset Governance Audit](https://github.com/Jnapier2/digital-asset-governance-case-study#readme) accepted all eight synthetic rows as valid and still flagged seven for review. Validation checks the fields and values. The review queue shows where a person needs to investigate before making a change.

<details>
<summary>Reproduce the priorities with Python and compare a second pair</summary>

Use the [reviewed project revision](https://github.com/Jnapier2/digital-asset-governance-case-study/tree/c9f26f2a42df2e99c5612e1f5ee04a0a7bf4e660) with Python 3.11 or newer. From its root, run the [audit script](https://github.com/Jnapier2/digital-asset-governance-case-study/blob/c9f26f2a42df2e99c5612e1f5ee04a0a7bf4e660/catalog_audit.py) against the bundled catalog.

```shell
python catalog_audit.py tests/fixtures/synthetic_catalog.csv --format json
```

Find `ASSET-004` in `review_queue.items` and compare its reasons with `ASSET-003`. Then compare `ASSET-001` and `ASSET-002`. Those filenames differ but their recorded checksums match. The audit flags both for comparison and leaves the catalog unchanged.

</details>

## Case management

**What happens to an open case when the process changes?** In the [Vendor Onboarding walkthrough](https://github.com/Jnapier2/workflow-case-management-platform/blob/98d25d5bc0f0fb3cf46f0113daca03510893cc50/docs/PORTFOLIO_DEMO_GUIDE.md), start with **Visual Workflow Studio**. An open case keeps the workflow revision it started with, so a reviewer can still identify the rules behind an earlier decision.

Follow the assigned owner in **Work Queues**, then look for the business calendar deadline, conditional approvals and audit history in the [Workflow & Case Management case study](workflow-case-management-platform.md) and walkthrough. These are steps for exploring the synthetic example.

## Data quality

Open the [Data Contract Monitor Public Edition 0.4.1](https://github.com/Jnapier2/data-contract-monitor/releases/download/public-edition-v0.4.1/Data-Contract-Monitor-Public-Edition-0.4.1.zip). Extract the ZIP and open `index.html`. Run **Clean orders**, then **Missing and duplicate order IDs**. Compare the [saved order report](evidence/reviewer-output-examples.md#data-contract-monitor) with your result. Row 3 has no ID and rows 1 and 2 share an ID. Select **Correct sample and recheck**. Confirm both rules clear and download the corrected JSON. The separate recorded findings below the orders table illustrate a wider contract. [Data Contract Monitor case study](data-contract-monitor.md) · [Data Contract Monitor release notes and checksum](https://github.com/Jnapier2/data-contract-monitor/releases/tag/public-edition-v0.4.1)

## Policy and governance

Open the [Policy Navigator Public Edition 0.4.1](https://github.com/Jnapier2/policy-procedure-navigator/releases/download/public-edition-v0.4.1/Policy-Navigator-Public-Edition-0.4.1.zip). Extract the ZIP and open `index.html`. Review **Who can review a vendor's security evidence?** as **Employee**, then as **Security reviewer**. Compare the decision cards. The employee receives no answer, while the security reviewer can follow a citation but cannot export the decision. In the **Administrator** scenario, download the current decision as JSON and compare it with the [saved Administrator decision](evidence/reviewer-output-examples.md#policy-navigator). Look for *Vendor Evidence Handling*, version 2.0, section 3. [Policy Navigator case study](policy-procedure-navigator.md) · [Policy Navigator release notes and checksum](https://github.com/Jnapier2/policy-procedure-navigator/releases/tag/public-edition-v0.4.1)

## Analytics

Read the [Chicago food inspections notebook and saved results](https://github.com/Jnapier2/chicago-food-inspections-analysis/blob/3c919b7e578069837de18d5537f1df0000ad1310/notebooks/chicago_food_inspections.ipynb). Compare inspection failures with facility risk by ZIP code. The two measures identify different areas for follow-up in the same historical extract. The [notebook setup and input snapshot](https://github.com/Jnapier2/chicago-food-inspections-analysis/tree/3c919b7e578069837de18d5537f1df0000ad1310) let you rerun the analysis.

For an interactive example, follow the [account analytics browser demo instructions](account-analytics/README.md#explore-the-demonstration). Choose **Missing input** to see why the rate is unavailable. Then choose **Genuine zero** and look for `DEMO-05`. Its spend counts even though its savings are zero. The records are fictional.

## Operational planning

Open the [Operations Intelligence 0.4.1 offline report](https://github.com/Jnapier2/operations-intelligence-platform/releases/download/v0.4.1-reviewer-demo/Operations_Intelligence_0.4.1_Reviewer_Demo_docs.1.zip). Extract the ZIP and open `index.html`. Compare how changes in demand and capacity affect the backlog estimate for fictional service requests. [Operations Intelligence case study](operations-intelligence-automation-platform.md) · [Operations Intelligence release notes and checksum](https://github.com/Jnapier2/operations-intelligence-platform/releases/tag/v0.4.1-reviewer-demo)

## Reliable automation

**Should a repeated report change the accepted total?** In the fictional Windows example, sample A arrives three times. A duplicate should leave the count alone. A conflicting report should prompt a review.

| Event | Reported units | Decision | Accepted units for this record |
| --- | ---: | --- | ---: |
| sample-A | 12 | Accept the first report | 12 |
| sample-A | 12 | Ignore the duplicate | 12 |
| sample-A | 15 | Flag the conflict for review | 12 |
| sample-B | 4 | Accept the independent report | 4 |

**Check the result yourself.** Extract [Evidence Reconciliation (Windows ZIP)](https://github.com/Jnapier2/automation-reliability-case-studies/releases/download/windows-demos-2026-11-28/evidence-reconciliation-windows.zip). In its folder, run `python -I -B .\review.py` with Python 3.11 or newer. Compare `sample-events.json` with the output. Only `sample-A` appears under `needs_review`. The demo keeps its state for one run. [Evidence Reconciliation instructions](https://github.com/Jnapier2/automation-reliability-case-studies/blob/windows-demos-2026-11-28/demos/evidence-reconciliation/README.md)

**Try a settings change.** [Configuration Change Preview (Windows ZIP)](https://github.com/Jnapier2/automation-reliability-case-studies/releases/download/windows-demos-2026-11-28/configuration-change-preview-windows.zip) shows what would change if a job limit went from two to three. The protected execution mode stays off limits. [Check the preview instructions](https://github.com/Jnapier2/automation-reliability-case-studies/blob/windows-demos-2026-11-28/demos/configuration-change-preview/README.md) or [read the configuration case study](configuration-change-review.md#try-the-windows-preview).

[Windows demo downloads and checksums](https://github.com/Jnapier2/automation-reliability-case-studies/releases/tag/windows-demos-2026-11-28)

## Verify a download

**Account Analyst** comes directly from this repository. The [package check](../tests/test_account_analytics_privacy.py) compares every file in the ZIP with the reviewed source and rights notice. If you have Git, run the command below from your download folder. Version 1.0.2 has Git blob ID `8a52835fd2673a33c273762aa5b6025811eb5b6f`.

```shell
git hash-object --no-filters account-analyst-1.0.2.zip
```

**Check a release offline.** From a trusted copy of this repository, use Python 3.11 or later to [verify a ZIP and its checksum](../tests/review_download.py). Save both files locally with their original names. Use a folder outside shared drives and cloud sync. If the pair is in your local Downloads folder, run this in PowerShell from the repository root.

```powershell
python -B tests/review_download.py "$HOME/Downloads/Data-Contract-Monitor-Public-Edition-0.4.1.zip"
```

A match identifies the repository and release tag. The check compares both files with the catalog and reads the ZIP members without extracting or running them. It does not test the application or scan for malware.

**For demos on GitHub Releases**, download the ZIP linked in the case study and its matching `.sha256` file. For the captured 0.4.1 reports, choose the filenames ending in `_docs.1.zip` and `_docs.1.zip.sha256`. Earlier files share the release page. Compare the first value in the sidecar with the PowerShell output. For example, run this from the Data Contract Monitor download folder.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath '.\Data-Contract-Monitor-Public-Edition-0.4.1.zip'
```

If the values differ, stop and check the filename and edition before opening the file. A match confirms the file agrees with the published checksum. Each case study records the scope of its software verification and the terms for evaluation.

[Full program index](README.md) · [GitHub profile](../README.md)

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
