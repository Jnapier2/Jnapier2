# Professional Portfolio Programs

Practical tools for trusted data, accountable workflows, and informed decisions.

This collection shows how I translate business and information-management challenges into software people can inspect and understand. The projects connect data quality with context, operational measures with follow-through, and automation with clear ownership and review.

[Open the reviewer guide](reviewer-guide.md) for a specific report, notebook, or demo and what to look for in it. To start without a download, [follow a policy citation](evidence/reviewer-output-examples.md#policy-navigator) or [compare three backlog scenarios](operations-intelligence-automation-platform.md#compare-the-backlog-scenarios).

[What counts as recovery?](evidence/recovery-decisions.md) Review redirected exports, conflicting edits and incident reports. [Try Recovery Review 1.1.0 (ZIP)](https://raw.githubusercontent.com/Jnapier2/Jnapier2/main/professional-portfolio/downloads/recovery-review-1.1.0.zip) to compare your decisions with recorded results.

## Explore the programs

| Project | What it makes possible | Available deliverable |
| --- | --- | --- |
| [Media Production Governance in Excel](media-production-governance.md) | Trace campaign spending to individual production costs, spot localization overruns and reconcile open purchase orders with posted invoices | [Production report (PDF)](evidence/media-production-governance.pdf) and [interactive Excel workbook](evidence/media-production-budget.xlsx?raw=true) with fictional records |
| [Gateway ENV Updater](configuration-change-review.md) | Review missing or ambiguous settings without silently changing working values | Case study, captured synthetic evidence, and a [separate Windows preview](https://github.com/Jnapier2/automation-reliability-case-studies/blob/windows-demos-2026-11-28/demos/configuration-change-preview/README.md) |
| [Media Link Collector](media-link-collector.md) | Review discovered media references with source context, explicit scope, and selected exports | Case study and retained synthetic TXT/CSV output; implementation remains private |
| [Media Metadata Preservation & Reconciliation](media-metadata-preservation.md) | Review proposed metadata changes, preserve existing information, and identify changes made outside the tool | Documentation-only case study with a documented reconciliation hold |
| [Gateway Website Search](gateway-website-search.md) | Find a product, support page, or account entrance using familiar language | Case study and [live Find panel](https://gatewayinformationgroup.com/) |
| [Gateway Directory](gateway-directory.md) | Find website and agent resources with inspectable sources, access requirements, and practical next steps | Public case study, [interactive directory](https://gatewayinformationgroup.com/directory), and JSON listings; implementation remains private |
| [Website Opportunity Scanner](website-opportunity-scanner.md) | Connect website findings with page evidence, clear priorities, and practical next steps | Public case study and [illustrative report](https://gatewayinformationgroup.com/website-opportunity-scanner#report); implementation remains private |
| [Data Contract Monitor](data-contract-monitor.md) | Check data against explicit business expectations before it affects reporting or decisions | [Run Data Contract Monitor Public Edition 0.4.1 (ZIP)](https://github.com/Jnapier2/data-contract-monitor/releases/download/public-edition-v0.4.1/Data-Contract-Monitor-Public-Edition-0.4.1.zip) · [Historical 0.3.4 release record](https://github.com/Jnapier2/data-contract-monitor/releases/tag/v0.3.4) for inspection only due to dependency advisories |
| [Workflow & Case Management Platform](workflow-case-management-platform.md) | Give requests an owner, a realistic service deadline, and a traceable path to completion | [Source](https://github.com/Jnapier2/workflow-case-management-platform) · [Vendor Onboarding walkthrough](https://github.com/Jnapier2/workflow-case-management-platform/blob/98d25d5bc0f0fb3cf46f0113daca03510893cc50/docs/PORTFOLIO_DEMO_GUIDE.md), v0.5.2 |
| [Policy and Procedure Navigator](policy-procedure-navigator.md) | Find applicable guidance, inspect supporting citations, and escalate questions the evidence cannot resolve | [Try Policy Navigator Public Edition 0.4.1 (ZIP)](https://github.com/Jnapier2/policy-procedure-navigator/releases/download/public-edition-v0.4.1/Policy-Navigator-Public-Edition-0.4.1.zip) · [0.3.2 setup and SQLite check](https://github.com/Jnapier2/policy-procedure-navigator#explore-the-reviewer-demo) |
| [Operations Intelligence & Automation Platform](operations-intelligence-automation-platform.md) | Compare demand and staffing changes against the starting backlog and see how much uncertainty remains | [0.4.1 saved scenario reports (ZIP)](https://github.com/Jnapier2/operations-intelligence-platform/releases/download/v0.4.1-reviewer-demo/Operations_Intelligence_0.4.1_Reviewer_Demo_docs.1.zip) · [0.3.1 setup and SQLite check](https://github.com/Jnapier2/operations-intelligence-platform#governed-local-mode) |
| [Data Governance & Lineage Portal](data-governance-lineage-portal.md) | Trace a shared metric to the reports that use it and review who can change its definition | [Follow the v0.3.2 change review](data-governance-lineage-portal.md#who-can-change-active-customers) in the public case study |
| [PC Reliability & Incident Intelligence Suite](pc-reliability-incident-intelligence-suite.md) | Reconstruct incidents, track recurring failures, and examine whether a change resolved the problem | Public case study with v0.3.1 qualification and a v0.3.5 Windows launch check |
| [Gateway Memory Guard](memory-reliability.md) | Examine memory pressure, process continuity, and gaps in observation without treating missing samples as healthy readings | Documentation-only case study with 0.3.1 Windows diagnostic and failure-handling evidence |

## Distinctive design choices

**Make evidence usable.** Validation results, policy citations, lineage, and incident timelines give reviewers a way to examine the basis for a conclusion rather than accept a score or summary at face value.

**Keep uncertainty visible.** The projects distinguish missing data from valid zeroes, incomplete policy evidence from a supported answer, and statistical association from a demonstrated cause.

**Connect insight with responsibility.** Ownership, review queues, approvals, and follow-up measures help connect an identified issue with a clear next action. These are design choices demonstrated across the collection, not claims that every project implements every feature.

## Interactive analytics example

[Account Analyst Portfolio Showcase](account-analytics/README.md) turns an Excel reporting question into a browser demo. Can you count a project with zero savings if another project has missing figures? [Check the worked example](account-analytics/README.md#which-spend-counts-toward-the-savings-rate) against the fictional records or [download the offline demo (ZIP)](https://raw.githubusercontent.com/Jnapier2/Jnapier2/main/professional-portfolio/downloads/account-analyst-1.0.2.zip).

Extract the ZIP and open `index.html`. Choose **Missing input**, then **Genuine zero**. The [page](account-analytics/index.html) shows which spend counts toward the rate, and the [calculation module](account-analytics/analytics.js) lets you trace each result. This example is a browser adaptation of earlier Excel work.

## Evidence and rights

The [edition guide](../PROJECT_FRAMEWORK.md#choose-an-edition) separates interactive demos from captured results. The [project catalog (JSON)](SHOWCASE_METADATA.json) records deliverable types, versions and evidence paths. Historical test counts apply to the versions listed. Linked repositories provide dated checks, examples, and evaluation limitations. Documentation-only case studies do not include their private source or executable applications.

Data Contract Monitor uses Apache-2.0. Workflow, Policy Navigator, and Operations Intelligence use their repositories' portfolio review licenses. The private case studies and synthetic analytics example follow the profile repository's rights notice. Public visibility does not itself grant an open-source license.

[Return to the GitHub profile](../README.md)

## Related work

- [Digital Asset Governance Audit](https://github.com/Jnapier2/digital-asset-governance-case-study) — [compare two records with the same filename](reviewer-guide.md#digital-asset-governance) and see why one needs attention first.
- [Chicago Food Inspection Outcomes](https://github.com/Jnapier2/chicago-food-inspections-analysis) — examine public records through reproducible analysis.
- [Automation Reliability Case Studies](https://github.com/Jnapier2/automation-reliability-case-studies) — explore recovery and evidence quality through case studies and two offline Windows demos.

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
