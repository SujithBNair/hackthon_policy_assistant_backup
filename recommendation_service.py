from services.llm_service import (
    ask_qwen
)

def generate_recommendations(
    comparison
):

    data = str(
        comparison[:20]
    )

    prompt = f"""
You are a compliance consultant.

Review these policy changes.

{data}

Provide:

1. Risks
2. Recommendations
3. Compliance concerns
4. Action items
"""

    return ask_qwen(
        prompt
    )