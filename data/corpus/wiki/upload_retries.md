# Handling archive upload failures

Updated: 2025-06-11

Forge retries a failed archive upload only for a network timeout or HTTP 429, 500, 502, 503 or 504 from object storage. The first attempt counts toward a maximum of four attempts per job. HTTP 403 is a permanent failure for this policy. Check the worker's upload permission instead of retrying it.

## Timing and completion

After failed attempts one, two and three, choose a random delay from zero up to 1, 2 and 4 seconds respectively. This spreads retries across workers. While waiting, the worker still owns the job and counts as busy. Reuse the original report ID and archive key. After a timeout, check whether the expected checksum is already present before sending the bytes again. If it matches, record success.

## Recovery

On a permanent failure or exhausted retries, move the job to the dead-letter queue `report-builds-failed` before acknowledging the original message. Page Storage Operations if ten or more jobs enter that queue in five minutes. Pause manual replays until storage latency recovers. Check the catalog for an existing completion before replaying a job.

This policy concerns worker uploads. A 503 from the membership service follows the API authorization policy, not this retry schedule.
