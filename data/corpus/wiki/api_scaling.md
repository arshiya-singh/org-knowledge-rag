# Scaling the export API

Updated: 2025-06-04

The stateless export API serves sign-in callbacks, report requests and download links. It runs behind a load balancer across two availability zones in eu-west-1. These replicas are separate from the Forge workers that process the report-builds queue.

## Capacity rule

Every 30 seconds, use the highest one-minute average request rate observed in the last three minutes. Divide that rate by 60 requests per second per replica and round up. Keep at least four replicas and at most 32. The scheduler spreads replicas evenly across zones when both zones are healthy. Only ready replicas receive traffic.

A rate of 420 requests per second calls for seven replicas, not seven per zone. If one zone fails, the scheduler can place all seven in the surviving zone. The four-replica floor does not guarantee full peak capacity during failover.

## Saturation

At 32 replicas the planning target is 1,920 requests per second. This is not a hard throughput limit. If the API is at its ceiling and p95 latency exceeds 400 ms for five minutes, page Compute Operations. Check catalog connection usage before increasing the ceiling. Raising the Forge worker limit does not add API capacity.
