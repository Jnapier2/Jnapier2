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

Enter both inputs on **Records**. Check the committed cost in `J11`, the line balance in `K11` and the Seasonal campaign balance on **Summary**.

| Scenario | Posted G11 | Open PO H11 | Committed | Voice-over line | Campaign |
| --- | ---: | ---: | ---: | ---: | ---: |
| $2,800 invoice posts | `21000` | `1400` | $22,400 | $1,400 over estimate | $2,500 remaining |
| $1,800 commitment reduction | `18200` | `2400` | $20,600 | $400 left | $4,300 remaining |
| Invoice counted twice | `21000` | `4200` | $25,200 | $4,200 over estimate | $300 over budget |

**Which change frees up budget?** Posting an invoice moves a cost from the open PO to actuals. Only the vendor’s confirmed reduction frees up funds. In the last row, the invoice was posted but the PO balance stayed open. Change `H11` to `1400` to clear the apparent campaign overrun. The voice-over line still needs attention.

Restore the starting values to repeat the exercise. **Summary** also flags missing inputs, duplicate record IDs and unmapped cost codes.

The PDF is a snapshot. The workbook recalculates locally with fictional year-to-date figures in USD. It contains no live data connections. Paid media placements are outside the scope of this example.

[Program index](README.md) · [Reviewer guide](reviewer-guide.md) · [GitHub profile](../README.md)

Copyright © 2026 Gateway Information Group LLC. All rights reserved.
