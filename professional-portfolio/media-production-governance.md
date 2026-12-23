# Media production governance in Excel

**Can a producer book another voice-over session?** In this fictional campaign, the budget shows **$2,500 remaining**. The voice-over and versioning line is already **$1,400 over estimate**. Before booking a pickup, the producer needs to confirm the additional cost and whether funds can move between lines.

[Read the production report (PDF)](evidence/media-production-governance.pdf) · [Download the Excel workbook (XLSX)](evidence/media-production-budget.xlsx?raw=true)

![Media production governance report cover with a cinema camera and the Seasonal campaign budget exception](assets/media-production-governance.png)

## What I built

I mapped source fields to reporting cells and built Excel formulas that updated the figures when the source data refreshed. This example recreates that approach with fictional production records. A reviewer can follow one cost through both the campaign budget and the year-to-date summary by cost category.

On **Summary**, the Seasonal campaign and the Localization category each show a positive balance. Both flag one line over estimate. Open **Records** and find `B02` to see the charge behind both flags.

| Seasonal campaign · USD | Approved estimate | Posted actuals | Open PO balance | Remaining |
| --- | ---: | ---: | ---: | ---: |
| Product films | $72,000 | $59,300 | $9,500 | $3,200 |
| **Voice-over and versioning** | **$21,000** | **$18,200** | **$4,200** | **−$1,400** |
| Music licensing | $9,500 | $8,200 | $800 | $500 |
| Agency production fees | $8,000 | $6,800 | $1,000 | $200 |
| **Campaign total** | **$110,500** | **$92,500** | **$15,500** | **$2,500** |

## What counts as an asset?

**Mapping** assigns original masters and cutdowns to **Creates** and market adaptations to **Localization**. The Seasonal campaign delivered three original assets and twelve localized versions. Music licensing supports those assets. Counting the license as another delivery would inflate the output total. The same distinction applies to talent usage and agency fees.

## Reconcile a dubbing invoice

Committed cost combines posted actuals with the unposted balance on the purchase order (PO). When an invoice posts against that PO, the open balance falls by the same amount. Leaving it unchanged would count the invoice twice.

Try each scenario in a copy of the workbook. Start with `Records!G11` at `18200` and `Records!H11` at `4200`.

| Scenario | Change on Records | Check committed cost in J11 and balance in K11 |
| --- | --- | --- |
| A $2,800 dubbing invoice posts against the PO | Set `G11` to `21000` and `H11` to `1400` | Committed cost stays at $22,400. The line remains $1,400 over estimate. |
| The vendor confirms a $1,800 reduction in the open commitment | Restore `G11` to `18200` and set `H11` to `2400` | Committed cost falls to $20,600. The line now has $400 left. |

**Catch a double count.** Restore the starting values, then post the invoice by changing only `G11` to `21000`. Leaving `H11` at `4200` counts the same invoice twice. The campaign appears **$300 over budget**. Reduce `H11` to `1400` and the campaign returns to **$2,500 remaining**. The producer can now separate a posting error from the real voice-over overrun.

Restore the starting values to repeat the exercise. **Summary** also flags missing inputs, duplicate record IDs and unmapped cost codes.

The PDF is a snapshot. The workbook recalculates locally with fictional year-to-date figures in USD. It contains no live data connections. Paid media placements are outside the scope of this example.

[Program index](README.md) · [Reviewer guide](reviewer-guide.md) · [GitHub profile](../README.md)

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
