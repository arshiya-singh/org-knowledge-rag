# ADR 14: Separate the two scaling policies

Accepted June 4, 2025. Cole recorded the rollout; the meeting minutes remain the source for individual recommendations.

We retained the 40-worker limit on Forge because the storage load test showed that write latency doubled at 48 concurrent writers. We did not transfer this cap to the Export API. Its 32-replica ceiling protects the shared catalog from connection pool exhaustion. The API uses request rate, whereas Forge uses ready jobs and busy workers.

Revisit the Forge cap after the next writer benchmark. Revisit the API ceiling only after testing with the reporting service online.
