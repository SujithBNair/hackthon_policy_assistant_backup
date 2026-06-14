HIGH_RISK = [
    "password",
    "authentication",
    "encryption",
    "security",
    "access control",
    "privileged access",
    "mfa",
    "multi factor"
]

MEDIUM_RISK = [
    "retention",
    "audit",
    "compliance",
    "logging"
]


def calculate_risk(comparison):

    high = 0
    medium = 0
    low = 0

    for item in comparison:

        text = (
            item.get("modern_text", "")
            + " "
            + item.get("legacy_text", "")
        ).lower()

        if any(
            x in text
            for x in HIGH_RISK
        ):
            high += 1

        elif any(
            x in text
            for x in MEDIUM_RISK
        ):
            medium += 1

        else:
            low += 1

    return {
        "high": high,
        "medium": medium,
        "low": low
    }