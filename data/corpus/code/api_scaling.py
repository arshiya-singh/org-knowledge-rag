"""Size the API using three one-minute request-rate samples."""

from math import ceil, isfinite


def api_replicas(rates: list[float]) -> int:
    if len(rates) != 3 or any(not isfinite(r) or r < 0 for r in rates):
        raise ValueError("expected three nonnegative finite rates")
    return min(32, max(4, ceil(max(rates) / 60)))


if __name__ == "__main__":
    assert api_replicas([0, 0, 0]) == 4
    assert api_replicas([420, 360, 300]) == 7
    assert api_replicas([420, 421, 300]) == 8
    assert api_replicas([2100, 1800, 900]) == 32
