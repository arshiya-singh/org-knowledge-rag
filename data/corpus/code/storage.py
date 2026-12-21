"""Archive eligibility, independent of the nightly physical deletion job."""

from datetime import datetime, timedelta, timezone

RETENTION = timedelta(days=30)
LINK_TTL_SECONDS = 300


def eligible_for_deletion(uploaded: datetime, now: datetime) -> bool:
    if uploaded.utcoffset() is None or now.utcoffset() is None:
        raise ValueError("use timezone-aware timestamps")
    return now.astimezone(timezone.utc) >= uploaded.astimezone(timezone.utc) + RETENTION


if __name__ == "__main__":
    start = datetime(2025, 5, 1, 12, tzinfo=timezone.utc)
    assert not eligible_for_deletion(start, start + timedelta(days=29))
    assert eligible_for_deletion(start, start + timedelta(days=30))
