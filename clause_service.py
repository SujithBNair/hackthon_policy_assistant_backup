import re

SECURITY = [
    "password",
    "authentication",
    "encryption",
    "security"
]

RETENTION = [
    "retention",
    "retain",
    "records"
]

AUDIT = [
    "audit",
    "compliance"
]


def detect_category(text):

    t = text.lower()

    if any(x in t for x in SECURITY):
        return "Security"

    if any(x in t for x in RETENTION):
        return "Retention"

    if any(x in t for x in AUDIT):
        return "Audit"

    return "General"


def extract_clauses(pages):

    clauses = []

    clause_counter = 1

    for page in pages:

        lines = page["text"].split("\n")

        for line in lines:

            line = line.strip()

            if len(line) < 20:
                continue

            clauses.append(
                {
                    "page": page["page"],
                    "clause_id": str(clause_counter),
                    "category": detect_category(line),
                    "text": line
                }
            )

            clause_counter += 1

    return clauses