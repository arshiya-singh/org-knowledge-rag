"""Map claims to an identity AFTER gateway verification. Not a JWT verifier."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Identity:
    subject: str
    org_id: str


def identity_from_verified_claims(claims: dict) -> Identity:
    subject = claims.get("sub")
    org = claims.get("org_id")
    if not all(isinstance(v, str) and v.strip() for v in (subject, org)):
        raise ValueError("missing identity claim")
    return Identity(subject, org)


if __name__ == "__main__":
    sample = {"sub": "user-17", "org_id": "org-coral"}
    assert identity_from_verified_claims(sample).org_id == "org-coral"
    try:
        identity_from_verified_claims({"sub": "user-17"})
    except ValueError:
        pass
    else:
        raise AssertionError("accepted a missing organization")
