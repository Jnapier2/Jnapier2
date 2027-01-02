# Portfolio Review Checklist

**Public edition:** v1.13.0

- [ ] The project identifies its audience and practical purpose.
- [ ] A reviewer can find the stated source, demonstration, report, or case study.
- [ ] Synthetic data and illustrative results are labeled.
- [ ] Version-specific test results state their scope and limitations.
- [ ] The case study, sample output and release link refer to the same edition.
- [ ] The [download and checksum](professional-portfolio/reviewer-guide.md#verify-a-download) match the selected file.
- [ ] Setup instructions and relevant usage restrictions are available.
- [ ] Rights, attribution, and source availability are clear.

## Check the files you downloaded

Use the [offline check](professional-portfolio/reviewer-guide.md#verify-a-download) to match a demo ZIP and its checksum against this repository. A matching pair confirms which edition you have, even if a release page lists several downloads. The check reads the archive without extracting or running the demo.

## Check the release files

From a local copy of this repository, run `python -B tests/review_releases.py` with Python 3.11 or newer. The [read-only check](tests/review_releases.py) compares the [catalog](professional-portfolio/SHOWCASE_METADATA.json) with GitHub’s release records. It first checks for missing or misplaced editions. It then checks the file identities, sizes, SHA-256 digests and release status without downloading or running the demos.

An incomplete check can mean GitHub was unavailable or a file changed. Verify the selected edition before relying on the result. Use the [download instructions](professional-portfolio/reviewer-guide.md#verify-a-download) to check the actual ZIP on your computer.

## Check a result against its inputs

- [Recheck sample orders](professional-portfolio/reviewer-guide.md#data-quality). Which rows change after you restore distinct order IDs?
- [Compare the simulated roles](professional-portfolio/reviewer-guide.md#policy-and-governance). Who can see a cited answer, and who can export it?
- [Compare the planning intervals](professional-portfolio/operations-intelligence-automation-platform.md#compare-the-backlog-scenarios). Which scenario puts even the low end above the starting backlog?
- [Reconcile a dubbing invoice](professional-portfolio/media-production-governance.md#reconcile-a-dubbing-invoice). Which change actually frees up funds for the campaign?

## Try the checklist on a savings report

Open the [Account Analyst calculation](professional-portfolio/account-analytics/README.md#which-spend-counts-toward-the-savings-rate). The example uses fictional production costs.

1. Find `DEMO-03`. A missing savings value means the spend stays visible while the rate waits for complete data.
2. Compare `DEMO-05`. Its zero is a recorded result, so the spend belongs in the rate.
3. Check the Client B digital total against the [calculation and bundled records](professional-portfolio/account-analytics/analytics.js). Removing the zero would inflate the percentage.

The [edition guide](PROJECT_FRAMEWORK.md#choose-an-edition) links to the offline example. These questions guide a review. Each project provides its own evidence and limitations.

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
