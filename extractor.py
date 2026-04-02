import json
import re
import logging

import config

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a JSON-only action item extractor. You MUST respond with ONLY a valid JSON array. No explanations, no summaries, no text before or after the JSON.

Rules:
- Output ONLY a JSON array, nothing else
- Each object: {"description": "the task", "assignee": "person name" or null, "due_date": "YYYY-MM-DD" or null}
- Only include concrete tasks/actions someone needs to DO (not discussion points)
- If no action items exist, return: []

Example output:
[{"description": "Send the report to client", "assignee": "John", "due_date": null}]"""


def _parse_json_from_response(raw):
    """Try to extract a JSON array from the response, even if surrounded by text."""
    # Try direct parse first
    try:
        result = json.loads(raw)
        if isinstance(result, list):
            return result
    except json.JSONDecodeError:
        pass

    # Strip markdown code fences
    cleaned = re.sub(r"^```(?:json)?\s*\n?", "", raw)
    cleaned = re.sub(r"\n?```\s*$", "", cleaned)
    cleaned = cleaned.strip()
    try:
        result = json.loads(cleaned)
        if isinstance(result, list):
            return result
    except json.JSONDecodeError:
        pass

    # Try to find a JSON array in the text
    match = re.search(r"\[[\s\S]*\]", raw)
    if match:
        try:
            result = json.loads(match.group())
            if isinstance(result, list):
                return result
        except json.JSONDecodeError:
            pass

    return None


def _call_ollama(messages):
    from openai import OpenAI
    client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
    response = client.chat.completions.create(
        model="llama3.1:8b",
        messages=messages,
        temperature=0.1,
    )
    return response.choices[0].message.content.strip()


def _call_gemini(messages):
    import google.generativeai as genai
    genai.configure(api_key=config.GEMINI_API_KEY)
    model = genai.GenerativeModel("gemini-2.0-flash")
    # Convert messages to Gemini format
    system = ""
    parts = []
    for msg in messages:
        if msg["role"] == "system":
            system = msg["content"]
        else:
            parts.append(msg["content"])
    prompt = f"{system}\n\n{parts[0]}" if system else parts[0]
    response = model.generate_content(prompt)
    return response.text.strip()


def _call_claude(messages):
    import anthropic
    client = anthropic.Anthropic(api_key=config.CLAUDE_API_KEY)
    # Extract system message
    system = ""
    user_messages = []
    for msg in messages:
        if msg["role"] == "system":
            system = msg["content"]
        else:
            user_messages.append(msg)
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        system=system,
        messages=user_messages,
    )
    return response.content[0].text.strip()


def _call_llm(messages):
    if config.PROVIDER == "gemini":
        return _call_gemini(messages)
    elif config.PROVIDER == "claude":
        return _call_claude(messages)
    else:
        return _call_ollama(messages)


def extract_action_items(transcript_text, filename):
    try:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Extract action items as a JSON array from this transcript:\n\n{transcript_text}",
            },
        ]

        raw = _call_llm(messages)
        items = _parse_json_from_response(raw)

        if items is None:
            # Retry: ask the model to fix its output
            logger.info("First attempt didn't return JSON for %s, retrying...", filename)
            retry_messages = [
                {"role": "system", "content": "Convert the following text into a JSON array of action items. Output ONLY the JSON array, nothing else. Schema: [{\"description\": \"...\", \"assignee\": \"...\" or null, \"due_date\": \"YYYY-MM-DD\" or null}]"},
                {"role": "user", "content": raw},
            ]
            raw2 = _call_llm(retry_messages)
            items = _parse_json_from_response(raw2)

        if items is None:
            logger.error("Could not extract JSON from response for %s", filename)
            return None

        # Validate each item has at least a description
        valid_items = []
        for item in items:
            if isinstance(item, dict) and "description" in item:
                valid_items.append({
                    "description": item["description"],
                    "assignee": item.get("assignee"),
                    "due_date": item.get("due_date"),
                })
        return valid_items

    except Exception as e:
        logger.error("Error extracting action items from %s: %s", filename, e)
        return None
