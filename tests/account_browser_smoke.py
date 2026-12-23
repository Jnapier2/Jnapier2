"""Sandboxed browser smoke test using the runner's installed browser.

No downloads or changes to browser policy. Test-generated files stay in a
project-local temporary directory that is removed after the run.
Copyright © 2026 Gateway Information Group LLC. All rights reserved.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "professional-portfolio" / "account-analytics"
DRIVER = r'''
"use strict";
const report = {width: innerWidth, passed: false};
try {
  const text = id => document.getElementById(id).textContent;
  const check = (ok, label) => { if (!ok) throw new Error(label); };
  const select = (id, value) => { const e=document.getElementById(id); e.value=value; e.dispatchEvent(new Event("change")); };
  check(text("count") === "12", "initial count");
  check(text("spend") === "$165,500", "initial spend");
  check(text("savings") === "$17,750", "initial savings");
  check(text("review") === "2", "initial quality");
  const clientA = document.querySelector("#groups tr").children;
  check(clientA[3].textContent === "$60,000", "client all spend");
  check(clientA[4].textContent === "$52,000", "client eligible spend");
  check(clientA[5].textContent === "$6,500", "client complete savings");
  check(clientA[6].textContent === "12.5%", "client rate denominator");
  select("client", "Client A"); check(text("count") === "4", "client filter");
  select("quality", "Review"); check(text("count") === "1", "quality filter");
  check(text("rate") === "Not available", "incomplete denominator");
  check(text("savings") === "Not available", "incomplete savings");
  check(document.querySelector("#groups tr").children[5].textContent === "Not available", "incomplete client savings");
  check(document.querySelectorAll("#bars meter").length === 0, "no meter for unavailable savings");
  check(document.querySelector("#bars strong").textContent === "Not available", "incomplete chart savings");
  const first = text("status");
  check(first.includes("Client A") && first.includes("$8,000") && first.includes("Review"), "review context");
  check(first.includes("Savings rate unavailable") && text("record-caption").includes("Awaiting review: 1"), "review caption");
  select("client", "Client C");
  check(text("status") !== first && text("status").includes("Client C") && text("status").includes("$10,000"), "distinct status");
  select("type", "Motion"); check(text("count") === "0", "empty filter");
  check(text("status").includes("Motion") && text("record-caption").includes("No projects"), "empty context");
  check(text("rate") === "Not available", "empty denominator");
  check(text("savings") === "Not available", "empty savings");
  document.getElementById("zero").click();
  check(text("status").includes("$2,000 savings ÷ $23,000 eligible spend = 8.7%") && text("count") === "2", "zero example");
  check(text("records").includes("DEMO-05"), "zero record");
  document.getElementById("missing").click();
  check(text("status") === first && text("records").includes("DEMO-03"), "missing example");
  select("quality", "Complete");
  check(text("record-caption").includes("Awaiting review: 0"), "complete caption");
  document.getElementById("reset").click(); check(text("count") === "12", "reset");
  check(text("record-caption").includes("Awaiting review: 2") && text("status").includes("All clients"), "reset context");
  const zero = [...document.querySelectorAll("#records tr")].find(row => row.cells[0].textContent === "DEMO-05");
  check(zero.cells[7].textContent === "$0" && zero.cells[9].textContent === "Complete", "genuine zero");
  for (const table of document.querySelectorAll(".table-wrap")) {
    check(table.tabIndex === 0 && table.getAttribute("role") === "group", "table keyboard target");
    check(document.getElementById(table.getAttribute("aria-labelledby"))?.textContent, "table accessible name");
    table.focus();
    check(document.activeElement === table, "table takes focus");
  }
  select("client", "not-a-client"); check(text("count") === "Not available", "invalid input clears stale result");
  check(text("record-caption").includes("No records available"), "clear stale caption");
  check(document.getElementById("records").children.length === 0, "invalid input clears records");
  document.getElementById("reset").click(); check(text("count") === "12", "reset after failure");
  check(text("error") === "", "error cleared");
  check(document.documentElement.scrollWidth <= innerWidth, "body overflow");
  report.passed = true;
} catch (e) {
  report.failure = e.message;
}
window.parent.postMessage(report, "*");
'''


VIEWPORT_HARNESS = r'''
<!doctype html>
<html lang="en">
<title>Account Analyst viewport checks</title>
<script>
  // File URLs may have opaque origins. Accept receipts only from this run's frames.
  window.addEventListener("message", (event) => {
    const frame = [...document.querySelectorAll("iframe")].find(item => item.contentWindow === event.source);
    if (!frame) return;
    const {width, passed, failure} = event.data;
    frame.dataset.viewport = Number.isInteger(width) ? width : 0;
    frame.dataset.smoke = passed === true ? "PASS" : "FAIL";
    if (/^[a-z0-9 ]+$/.test(failure ?? "")) frame.dataset.failure = failure;
  });
</script>
<body>
  <iframe width="1280" height="1000" title="Desktop simulation" src="index.html"></iframe>
  <iframe width="320" height="1000" title="Reflow simulation" src="index.html"></iframe>
  <iframe width="390" height="1000" title="Narrow-screen simulation" src="index.html"></iframe>
</body>
</html>
'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", type=Path, help="Absolute path to an installed Chrome or Chromium executable.")
    selected = parser.parse_args().browser
    if selected and (not selected.is_absolute() or not selected.is_file()):
        parser.error("--browser must be an absolute path to an installed executable")
    browser = str(selected) if selected else next(
        (path for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")
         if (path := shutil.which(name))),
        None,
    )
    if not browser:
        print("BROWSER SMOKE BLOCKED: no installed Chrome/Chromium; no browser downloaded.")
        return 2
    with tempfile.TemporaryDirectory(prefix=".account-browser-", dir=ROOT) as folder:
        work = Path(folder)
        browser_name = Path(browser).name
        shutil.copyfile(DEMO / "analytics.js", work / "analytics.js")
        html = (DEMO / "index.html").read_text(encoding="utf-8")
        # Add a same-origin test driver without changing the application or its CSP.
        html = html.replace('</head>', '<script src="smoke.js" defer></script></head>')
        (work / "index.html").write_text(html, encoding="utf-8")
        (work / "smoke.js").write_text(DRIVER, encoding="utf-8")
        harness = work / "viewports.html"
        harness.write_text(VIEWPORT_HARNESS, encoding="utf-8")
        run = subprocess.run([
            browser, "--headless", "--dump-dom", "--no-first-run",
            "--disable-background-networking", "--force-device-scale-factor=1",
            "--window-size=1440,1000", "--virtual-time-budget=3000",
            f"--user-data-dir={work / 'profile'}", f"--disk-cache-dir={work / 'cache'}",
            harness.as_uri(),
        ], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=40)
        results = []
        for width in (1280, 390, 320):
            frame = re.search(rf'<iframe width="{width}"[^>]*>', run.stdout)
            attributes = frame[0] if frame else ""
            actual = re.search(r'data-viewport="(\d+)"', attributes)
            actual_width = int(actual.group(1)) if actual else None
            passed = run.returncode == 0 and 'data-smoke="PASS"' in attributes and actual_width == width
            receipt = {"requested_width": width, "actual_width": actual_width,
                       "passed": passed, "exit_code": run.returncode}
            failure = re.search(r'data-failure="([a-z0-9 ]+)"', attributes)
            if failure:
                receipt["check_failed"] = failure.group(1)
            results.append(receipt)
        passed = all(check["passed"] for check in results)
        # Report assertions and measurements only, without raw browser output.
        print(json.dumps({"browser": browser_name, "checks": results,
                          "result": "PASS" if passed else "FAIL_OR_BLOCKED",
                          "sandbox_disabled": False}))
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, subprocess.TimeoutExpired):
        print("BROWSER SMOKE BLOCKED: browser unavailable or timed out; no policy or sandbox change attempted.")
        raise SystemExit(2)
