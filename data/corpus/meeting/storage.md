# Archive lifecycle decisions

Date: 2025-05-21 (UTC)

16:00 Uma (Storage): We considered keeping archives for 90 days. Looking at the last quarter, fewer than one percent of downloads happened after day 30.

16:02 Sam (Finance): Can customers rebuild an old report if the archive is gone?

16:02 Eli (API): Yes, from the reporting system. Deleting an export doesn't delete the underlying records.

16:03 Uma: Then let's keep 30 days. Cleanup runs at 02:00 UTC. The API should stop issuing links at the cutoff instead of waiting for the next sweep.

16:04 Priya (Access): What about the proposal for hour-long links? Someone removed from a project could keep using one for the rest of that hour.

16:05 Eli: We'll stick to five minutes. The client can ask for a fresh URL after another permission check.

16:06 Uma: I'll document the separate 24-hour cleanup rule for abandoned multipart uploads. Support has been confusing that with report retention.
