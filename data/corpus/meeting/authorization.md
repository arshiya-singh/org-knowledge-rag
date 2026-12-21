# Billing team access request

Date: 2025-05-19 (UTC)

14:00 Sam (Finance): A billing administrator got a 403 trying to download the Reef project report. They can already see the invoice. Is that intentional?

14:01 Priya (Access): Yes. Reports can include customer-level activity that isn't on the invoice. We agreed not to bundle that access with the billing role.

14:03 Sam: Could we grant read access just to Reef without making them an editor?

14:03 Priya: Yes. Ask the project owner for a reader binding in the same organization. That won't grant access to the Bay project.

14:05 Eli (API): One support detail: last Thursday we returned 403 during a membership outage. The lookup hadn't actually completed. We've changed that path to 503 and still withhold the link.

14:06 Sam: I'll update the finance checklist. No blanket permission change.
