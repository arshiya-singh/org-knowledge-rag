# Report download policy

Updated: 2025-05-20

The export API checks permissions before issuing a download link. It loads the report's organization and project from the report catalog, not from query parameters. Role bindings come from the membership service and are scoped to a project.

## Who can download?

First require the caller's organization to match the report's organization. Within that organization, a project reader or project editor can download reports for that project. A billing administrator has no implicit report access. Even the report creator needs a current binding. Deny by default.

An authenticated caller without access receives HTTP 403. Write a denial event containing the request ID, subject and report ID. Do not issue a storage link. If the membership service is unavailable, return HTTP 503 without issuing a link; do not treat an outage as an empty membership list.

## Revocation

Check membership on every link request. Removing a binding prevents new links, but a previously issued URL can still work until it expires. See the archive storage guide for the link lifetime.
