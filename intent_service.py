def detect_intent(text):

    text = text.lower()

    greetings = [
        "hi",
        "hello",
        "hey",
        "how are you",
        "good morning",
        "good evening"
    ]

    if text in greetings:
        return "greeting"

    policy_keywords = [
        "policy",
        "password",
        "security",
        "retention",
        "audit",
        "compliance",
        "risk",
        "clause",
        "change"
    ]

    if any(
        x in text
        for x in policy_keywords
    ):
        return "policy"

    return "general"