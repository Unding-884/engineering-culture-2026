"""Перевірка доступності сервісу через GET /health зі стандартної бібліотеки."""

import sys
import urllib.error
import urllib.request


def main() -> int:
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        print("Usage: python tools/healthcheck.py <base_url>", file=sys.stderr)
        return 1

    url = sys.argv[1].rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=3) as response:
            return 0 if response.status == 200 else 1
    except (urllib.error.URLError, TimeoutError, OSError):
        return 1


if __name__ == "__main__":
    sys.exit(main())
