# Harbor sign-in incident review

Date: 2025-05-14 (UTC)

11:00 Theo (Support): We had 31 reports of successful sign-in followed by a 401 on the first export request. Refreshing the page didn't help.

11:01 Lin (Identity): The gateway logged audience mismatches. The affected web release sent the ID token, whose audience is the web client. The API expects an access token for exports-api.

11:03 Jo (Web): We rolled back at 10:42 UTC. The error rate returned to baseline within two minutes. I'll add a client integration test that checks which token reaches the API.

11:04 Theo: Should support ask for a copy of the token?

11:04 Lin: No. Ask for the request ID. We can look up the rejection category without collecting credentials.

11:05 Jo: I'll also separate the messages for a failed sign-in and a permissions denial. Right now both tell the user to sign in again.
