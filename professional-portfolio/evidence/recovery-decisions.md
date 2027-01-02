# What counts as recovery?

A media archivist wants to undo a filename change. An operations analyst wants to close an incident after a restart. In both cases the next decision depends on exactly what changed.

**Documentation-only case study** · [Inspect the recorded results (JSON)](recovery-examples.json)

These results come from separate Windows tests on January 2, 2027, with fictional records and generated files. They cover the decisions below, with no live service or media library involved.

## What does undoing a rename restore?

The Media Tagger 0.5.25 test build updated the title and artist, then gave the file a descriptive name. The last step used the saved rename record to reverse the name change.

| Step | Filename | Embedded title |
| --- | --- | --- |
| Original | `clip-07.mp3` | Working title |
| After editing and renaming | `River Hours - Late Light - Rock - Alternative Rock.mp3` | Late Light |
| After undoing the rename | `clip-07.mp3` | Late Light |

**The old filename came back. The edited title stayed.** An archivist who also needs the original tags should restore them from a backup. The rename record alone cannot recover those values.

The tag edit changed the file as a whole. A byte comparison showed that the audio frames stayed identical, and the note “Keep the alternate take.” survived. In a separate rename-only check, every byte stayed the same.

### What if someone else has replaced the file?

In another test, a different file took the place of the renamed file before the reversal. Its size and modification time matched exactly. Media Tagger blocked the reversal and left the replacement intact. In a separate check, an occupied destination stopped the initial rename and both files kept their original contents.

## Does a restart close an incident?

A support analyst reviewing an automation run needs evidence that work resumed. Compare the evidence in each example with the status recorded in the exported report.

| Evidence available to the analyst | Status in the report |
| --- | --- |
| Restart only | Open |
| Different run | Open |
| Earlier result | Open |
| Same timestamp | Open |
| Later result with an error | Open |
| Later successful work in the same run | In history |

**Only the later successful work in the same run moved the incident into history.** The original incident time remained visible in every example. That lets the next analyst trace what happened even after the problem clears.

Each test input included a distinctive marker. A check of every filename and file body in the exported archives found no copy of it. This check covers that marker only.

[Compare the observations](recovery-examples.json) · [Return to the reviewer guide](../reviewer-guide.md)

Copyright © 2027 Gateway Information Group LLC. All rights reserved.
