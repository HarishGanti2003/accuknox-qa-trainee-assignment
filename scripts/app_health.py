#!/usr/bin/env python3
"""Problem 2.4: Application Health Checker.

Checks whether an application is 'up' or 'down' from its HTTP status code:
2xx/3xx = UP (exit 0); 4xx/5xx, timeout or connection error = DOWN (exit 1).

Usage:
    python3 scripts/app_health.py [url] [--timeout 5] [--retries 1]

Default URL is http://localhost:4499 (the Wisecow app).
No third-party packages needed.
"""
import argparse
import sys
import time
import urllib.error
import urllib.request


def check_once(url, timeout):
    """Return (is_up, detail)."""
    request = urllib.request.Request(url, headers={"User-Agent": "app-health-checker/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status < 400, f"HTTP {response.status}"
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}"
    except Exception as e:  # DNS failure, refused connection, timeout, TLS error...
        return False, f"unreachable ({e})"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", default="http://localhost:4499")
    parser.add_argument("--timeout", type=float, default=5)
    parser.add_argument("--retries", type=int, default=1,
                        help="extra attempts before declaring DOWN")
    args = parser.parse_args()

    detail = ""
    for attempt in range(args.retries + 1):
        is_up, detail = check_once(args.url, args.timeout)
        if is_up:
            print(f"UP: {args.url} returned {detail}")
            return 0
        if attempt < args.retries:
            time.sleep(1)
    print(f"DOWN: {args.url} -> {detail}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
