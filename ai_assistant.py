import os


def ask_ai(error_message):
    """Send a demo error message to an LLM and return troubleshooting guidance.

    Use only synthetic/demo logs. Do not send passwords, API keys, personal data,
    or confidential company logs to an external AI service.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured")

    # This import is optional so the basic project runs without the AI package.
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    prompt = f"""
You are a cautious junior DevOps incident assistant.
Analyze this synthetic application error:
{error_message}

Return:
1. Likely cause (state uncertainty clearly).
2. Evidence from the supplied message.
3. Three safe investigation steps.
4. One prevention idea.
Do not claim you checked systems that you cannot access.
Do not recommend destructive commands or automatic production changes.
"""
    response = client.responses.create(model=model, input=prompt)
    return {"explanation": response.output_text}
