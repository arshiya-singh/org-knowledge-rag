# June 10 incident: delayed archives

On June 10, object storage returned 503s starting at 08:12 UTC. Forge workers retried together at two-second intervals. The synchronized retries amplified the write slowdown. Customers waited for newly generated files even though the Export API accepted requests normally. Storage latency recovered at 08:24 UTC after the team paused replays.

## Follow-up

Mira proposed randomized retry delays and a four-attempt limit. Uma documented the write bottleneck. Eli requested a separate completion indicator to capture late exports. The team rejected raising the Forge worker ceiling during the slowdown because additional writers would amplify the retry traffic. The review did not establish what triggered the first 503.
