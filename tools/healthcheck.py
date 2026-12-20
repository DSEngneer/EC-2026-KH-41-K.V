"""Перевірка живості сервісу.

    python3 tools/healthcheck.py http://127.0.0.1:8000

Стукає в <адреса>/health і виходить з кодом 0, якщо відповідь 200, і з 1 в
усіх інших випадках: інший код, сервіс не відповідає, таймаут. Лише
стандартна бібліотека.
"""

import sys
import urllib.error
import urllib.request

TIMEOUT_SECONDS = 5


def check(base_url: str) -> tuple[bool, str]:
    url = base_url.rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        return False, f"{url}: код {error.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        reason = getattr(error, "reason", error)
        return False, f"{url}: не відповідає ({reason})"
    if status == 200:
        return True, f"{url}: 200"
    return False, f"{url}: код {status}"


def main() -> int:
    if len(sys.argv) != 2:
        print("Використання: python3 tools/healthcheck.py http://127.0.0.1:8000", file=sys.stderr)
        return 2
    ok, message = check(sys.argv[1])
    print(message, file=sys.stdout if ok else sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
