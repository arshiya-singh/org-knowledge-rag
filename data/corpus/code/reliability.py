"""Compute remaining whole-event budgets from prefiltered 30-day counts."""


def remaining_budget(total: int, bad: int, objective: str):
    if not 0 <= bad <= total:
        raise ValueError("invalid event counts")
    denominator = {"availability": 1000, "completion": 100}[objective]
    if total == 0:
        return None
    return total // denominator - bad


if __name__ == "__main__":
    assert remaining_budget(25000, 20, "availability") == 5
    assert remaining_budget(25000, 25, "availability") == 0
    assert remaining_budget(1200, 13, "completion") == -1
    assert remaining_budget(0, 0, "completion") is None
