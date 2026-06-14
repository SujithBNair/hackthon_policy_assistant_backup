from openai import OpenAI
import re

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="EMPTY"
)

def clean_response(text):

    # Remove <think>...</think>
    text = re.sub(
        r"<think>.*?</think>",
        "",
        text,
        flags=re.DOTALL
    )

    # Extra safety
    text = text.replace("<think>", "")
    text = text.replace("</think>", "")

    return text.strip()


def ask_qwen(prompt):

    response = client.chat.completions.create(
        model="qwen3",
        messages=[
            {
                "role": "system",
                "content": """
You are a professional Policy AI Assistant.

Rules:
- Never output reasoning.
- Never output <think> tags.
- Return only the final answer.
"""
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    answer = response.choices[0].message.content

    return clean_response(answer)