# Export service reliability objectives

Updated: 2025-06-18

Northstar tracks two customer outcomes over a rolling 30-day window. Both objectives use event counts, not minutes of downtime. The reliability dashboard refreshes every five minutes.

## API availability

At least 99.9% of eligible API requests must succeed. Count HTTP 2xx and 3xx responses as good. Count 5xx responses, gateway timeouts without a response and HTTP 429 as bad. Exclude other 4xx responses and health probes. Count each request once. For example, an invalid token returning 401 is excluded, but a membership outage returning 503 consumes budget.

## Export completion

At least 99% of accepted jobs must have a downloadable archive within ten minutes of acceptance. Measure jobs whose ten-minute deadline falls in the window. Count each report ID once, regardless of retries. A job completed exactly at its deadline is good. A late success remains a miss, even after a successful replay.

## Release policy

For each objective, round the allowed number of bad events down to a whole event. If either objective exceeds its allowance, freeze nonessential export releases until both objectives are met again. Incident fixes can proceed with approval from the on-call lead. If there are zero eligible events, display no data rather than claiming 100% success.
