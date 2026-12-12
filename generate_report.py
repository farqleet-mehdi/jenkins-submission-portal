"""Turn pytest's results.xml into report.json."""
import json
import os
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

RESULTS_FILE = "results.xml"
REPORT_FILE = "report.json"


def read_tests(path):
    """Return one entry per test: its name, result and failure message (if any)."""
    tests = []
    for case in ET.parse(path).getroot().iter("testcase"):
        problem = case.find("failure")
        if problem is None:
            problem = case.find("error")
        tests.append({
            "name": case.get("name"),
            "result": "failed" if problem is not None else "passed",
            "failure_message": (problem.get("message") or "").strip() if problem is not None else None,
        })
    return tests


def build_report(tests):
    """Combine the test results with the Jenkins build details."""
    passed = sum(1 for t in tests if t["result"] == "passed")
    failed = len(tests) - passed
    return {
        # Jenkins fills these in while the pipeline runs.
        "job_name": os.environ.get("JOB_NAME", "local"),
        "build_number": os.environ.get("BUILD_NUMBER", "local"),
        "agent_name": os.environ.get("NODE_NAME", "local"),
        "repository": os.environ.get("GIT_URL", "local"),
        "branch": os.environ.get("GIT_BRANCH", "local"),
        "commit_sha": os.environ.get("GIT_COMMIT", "local"),
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "tests": tests,
        "total": len(tests),
        "passed": passed,
        "failed": failed,
        "overall_status": "passed" if tests and failed == 0 else "failed",
    }


def main():
    if os.path.exists(RESULTS_FILE):
        report = build_report(read_tests(RESULTS_FILE))
    else:
        report = build_report([])
        report["error"] = f"{RESULTS_FILE} was not created, so the tests did not run."

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
