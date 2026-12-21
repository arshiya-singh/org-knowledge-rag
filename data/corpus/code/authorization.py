"""Download decision after successful identity, catalog and membership lookups."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Report:
    org_id: str
    project_id: str


def can_download(caller_org: str, report: Report,
                 project_roles: dict[str, set[str]]) -> bool:
    if not caller_org or caller_org != report.org_id:
        return False
    roles = project_roles.get(report.project_id, set())
    return bool(roles & {"reader", "editor"})


if __name__ == "__main__":
    report = Report("org-coral", "reef")
    bindings = {"reef": {"reader"}, "bay": {"editor"}}
    assert can_download("org-coral", report, bindings)
    assert not can_download("org-fern", report, bindings)
    assert not can_download("org-coral", report, {"bay": {"editor"}})
    assert not can_download("org-coral", report, {"reef": {"billing_admin"}})
