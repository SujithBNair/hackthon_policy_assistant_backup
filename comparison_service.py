from difflib import SequenceMatcher

def compare_clauses(
    legacy_clauses,
    modern_clauses
):

    results = []

    matched_modern = set()

    for legacy in legacy_clauses:

        best_score = 0
        best_match = None
        best_idx = -1

        for idx, modern in enumerate(modern_clauses):

            score = SequenceMatcher(
                None,
                legacy["text"],
                modern["text"]
            ).ratio()

            if score > best_score:
                best_score = score
                best_match = modern
                best_idx = idx

        if best_score > 0.95:

            status = "Unchanged"

        elif best_score > 0.60:

            status = "Modified"

        else:

            status = "Removed"

        if best_idx >= 0:
            matched_modern.add(best_idx)

        results.append({
            "legacy_text": legacy["text"],
            "modern_text": best_match["text"]
            if best_match else "",
            "status": status,
            "score": round(best_score, 2)
        })

    # Find Added clauses
    for idx, modern in enumerate(modern_clauses):

        if idx not in matched_modern:

            results.append({
                "legacy_text": "",
                "modern_text": modern["text"],
                "status": "Added",
                "score": 0
            })

    return results