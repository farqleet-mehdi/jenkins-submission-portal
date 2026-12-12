"""Send report.json to the local report receiver.

Uses only the standard library, so it works even if installing dependencies failed.
"""
import os
import sys
import urllib.request

RECEIVER_URL = os.environ.get("RECEIVER_URL", "http://127.0.0.1:5001/report")


def main():
    with open("report.json", "rb") as f:
        data = f.read()

    request = urllib.request.Request(
        RECEIVER_URL, data=data, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            print(f"Report sent to {RECEIVER_URL} (HTTP {response.status})")
    except OSError as exc:
        print(f"Could not send the report to {RECEIVER_URL}: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
