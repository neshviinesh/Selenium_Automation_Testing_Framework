"""Turns pytest's junit.xml into a Markdown summary for the GitHub Actions job page.

Usage: python .github/scripts/junit_summary.py reports/junit.xml >> "$GITHUB_STEP_SUMMARY"
"""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def main(path: str) -> None:
    xml_file = Path(path)
    if not xml_file.exists():
        print("### Test results\n\nNo `junit.xml` was produced (tests did not start).")
        return

    root = ET.parse(xml_file).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))

    total = failures = errors = skipped = 0
    seconds = 0.0
    for suite in suites:
        total += int(suite.get("tests", 0))
        failures += int(suite.get("failures", 0))
        errors += int(suite.get("errors", 0))
        skipped += int(suite.get("skipped", 0))
        seconds += float(suite.get("time", 0))
    passed = total - failures - errors - skipped

    status = "PASSED" if failures + errors == 0 else "FAILED"
    print(f"### Test results: {status}\n")
    print("| Total | Passed | Failed | Errors | Skipped | Duration |")
    print("|---:|---:|---:|---:|---:|---:|")
    print(f"| {total} | {passed} | {failures} | {errors} | {skipped} | {seconds:.0f}s |\n")

    problems = []
    for case in root.iter("testcase"):
        for kind in ("failure", "error"):
            node = case.find(kind)
            if node is not None:
                message = (node.get("message") or "").splitlines()
                problems.append(
                    (case.get("classname", ""), case.get("name", ""), message[0] if message else "")
                )

    if problems:
        print("**Failed tests**\n")
        for classname, name, message in problems:
            print(f"- `{classname}::{name}` - {message[:200]}")
        print("\nScreenshots and the full HTML report are in the run's **Artifacts**.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "reports/junit.xml")
