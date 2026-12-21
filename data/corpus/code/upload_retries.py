"""Return the retry delay in seconds, or None to stop retrying an upload."""

from __future__ import annotations

from random import uniform

TRANSIENT = {429, 500, 502, 503, 504}


def retry_delay(attempt: int, status: int | str) -> float | None:
    if not 1 <= attempt <= 4:
        raise ValueError("attempts start at one and end at four")
    if attempt == 4 or (status != "timeout" and status not in TRANSIENT):
        return None
    return uniform(0, 2 ** (attempt - 1))


if __name__ == "__main__":
    assert 0 <= retry_delay(1, 429) <= 1
    assert 0 <= retry_delay(3, "timeout") <= 4
    assert retry_delay(4, 503) is None
    assert retry_delay(1, 403) is None
