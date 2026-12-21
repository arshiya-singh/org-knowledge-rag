"""One sizing sample for the forge worker pool; excludes stabilization."""

from math import ceil


def desired_workers(ready_jobs: int, busy_workers: int) -> int:
    if ready_jobs < 0 or busy_workers < 0:
        raise ValueError("queue metrics cannot be negative")
    target = busy_workers + ceil(ready_jobs / 8)
    return max(2, min(40, target))


if __name__ == "__main__":
    assert desired_workers(0, 0) == 2
    assert desired_workers(17, 4) == 7
    assert desired_workers(320, 3) == 40
