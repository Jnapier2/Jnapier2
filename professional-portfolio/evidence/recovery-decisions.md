# What counts as recovery?

One file goes missing from a collection. A colleague replaces a file just before you undo a rename. A failed job restarts. What evidence would you need before marking each problem resolved?

**Documentation-only case study with a separate offline exercise** · [Inspect the recorded results (JSON)](recovery-examples.json)

## Try the decisions

[Try Recovery Review 1.1.0 (ZIP)](https://raw.githubusercontent.com/Jnapier2/Jnapier2/main/professional-portfolio/downloads/recovery-review-1.1.0.zip). Extract the ZIP, open `index.html` and choose an action in each case. Use **Review differences** to return to decisions that differed from the recorded results. Change an answer to compare the alternatives. The exercise uses fictional data and runs offline. It never contacts a service or changes your files.

![Recovery Review showing the decision to stop an export when the destination points elsewhere](../assets/recovery-review.png)

## Should the export proceed?

A support analyst needs a diagnostic report. The folder has the expected name, but it opens somewhere else. Saving the report there could put it in the wrong hands.

In a Windows test of Image Downloader 2026.10.05.5, the export folder was a directory junction pointing to an empty test folder. **The export stopped and the target folder stayed empty.** The analyst could check the destination before trying again.

A separate check tested a conflict in the file inventory. Two records differed only in capitalization. Windows identified them as the same file. The move stopped and the original contents stayed intact.

Both examples used synthetic data on January 2, 2027. The folder test covers a Windows directory junction only. The names in the duplicate records example are illustrative.

## What if an image goes missing?

A collection manager needs to restore a missing file without replacing a good copy. In a Windows test of a revised Image Downloader 2026.10.05.5 build, the first collection saved two synthetic images from a local page. After one file was deleted, the update fetched one image and skipped the one still present.

A separate test checked whether a full queue could finish a backlog larger than its capacity. It started with 100 jobs in the queue and seven waiting. Each simulated job returned success without transferring an image. The test allowed 12 seconds to reach idle and checked that no work remained.

| Windows test condition | Completed jobs | Time through completion checks | Jobs left |
| --- | ---: | ---: | ---: |
| Standard run | 107 | 7.56 s | 0 |
| Competing disk writes | 107 | 7.30 s | 0 |
| Delayed writes | 107 | 8.84 s | 0 |

Each row represents one run on January 2, 2027. The delayed run added 10 milliseconds per file sync. The times describe local queue handling on the test machine. They cannot predict internet download speeds. The [available Windows application](https://github.com/Jnapier2/image-downloader/releases/tag/v2026.08.09.1-security.1) is an earlier release.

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
