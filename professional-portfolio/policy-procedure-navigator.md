# Policy and Procedure Navigator

**Find applicable guidance—and see the evidence that supports it.**

Policy and Procedure Navigator helps people locate relevant policy material, understand its supporting evidence, and take a controlled next step. It combines cited answers with permission checks, document-status checks, and structured follow-up when the available material cannot support a reliable conclusion.

Start with the [Interactive Reviewer Edition 1.0.0 ZIP](https://github.com/Jnapier2/policy-procedure-navigator/releases/download/reviewer-edition-v1.0.0/Policy-Navigator-Interactive-Reviewer-Edition-1.0.0.zip) · [Release notes and checksum](https://github.com/Jnapier2/policy-procedure-navigator/releases/tag/reviewer-edition-v1.0.0)

Try a fictional question, follow its citations, and compare simulated role outcomes. The Administrator scenario unlocks a local decision download. You can also [compare the roles on GitHub](evidence/reviewer-output-examples.md#policy-navigator) or [read a saved Administrator decision (JSON)](evidence/policy-navigator-reviewer-report.json).

[Captured 0.4.1 reports](https://github.com/Jnapier2/policy-procedure-navigator/releases/download/v0.4.1-reviewer-demo/PolicyNavigator_0.4.1_Reviewer_Demo_docs.1.zip) · [Demo release notes and checksum](https://github.com/Jnapier2/policy-procedure-navigator/releases/tag/v0.4.1-reviewer-demo) · [0.3.2 setup and SQLite check](https://github.com/Jnapier2/policy-procedure-navigator#explore-the-reviewer-demo)

The captured reports compare a cited vendor-approval answer, the same fictional security question under two roles, and the results of an administrator export. Those results come from the November 14, 2026 check. Extract the report ZIP and open `index.html` to inspect them. The 0.3.2 setup link is for the historical source application.

## What you can run

The interactive ZIP simulates roles against bundled questions and policies. A change of role lets you compare answers and export permissions on the same question. These controls illustrate a review process without signing anyone into a real account.

## Source application capabilities

Answers link to document and section citations. The navigator considers access permissions, classification, effective dates, expiration, and draft status. Review queues and workflow templates support clarification, exceptions, and policy updates rather than leaving an unanswered question without a route forward.

## What makes the design distinctive

Finding a relevant passage is not treated as sufficient evidence that it applies. The design considers whether the material is current and accessible to the requester, and explicitly withholds unsupported answers. Uncertainty becomes a visible review task instead of being hidden behind confident wording.

## Why it is useful

The project demonstrates a more accountable way to navigate policy collections: make guidance traceable, keep obsolete or restricted material in context, and connect unresolved questions with follow-up. The historical 0.3.2 source application includes document-status examples. The interactive edition focuses on citations, simulated role outcomes, requests for review, and local decision export.

<details>
<summary>Version-specific evidence and evaluation limits</summary>

## Verification

Version 0.3.2 (`PP-GKWA-0.3.2-B20260831-EXPORTENTRY1`) collected 67 test cases; the suite passed with one environment-dependent symbolic-link check skipped. Release identity verified 83/83 managed files, and a fresh public clone passed the same gate. The [Windows release gate](https://github.com/Jnapier2/policy-procedure-navigator/actions/runs/38115303661) records those historical checks against the [inspected 0.3.2 source snapshot](https://github.com/Jnapier2/policy-procedure-navigator/tree/5b8d7e7f633c1218f85b6c3ead423a1988c43dc9).

Use that snapshot to inspect the source. For a runnable evaluation, follow the current setup linked above, which uses an updated PDF dependency. [Historical pypdf advisory](https://github.com/advisories/GHSA-5849-834g-hvw5)

The included content is synthetic. The project is a reviewable portfolio demonstration, not legal advice, a production policy authority, or a substitute for enterprise access management. The repository's portfolio review license applies.

</details>

[Program index](README.md) · [Reviewer guide](reviewer-guide.md) · [GitHub profile](../README.md)

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
