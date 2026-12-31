"""One chat call with token accounting. Every call is recorded so the report can count tokens per agent."""

import json
import os
import time

from openai import OpenAI

MODEL = os.environ.get("DEJAFIX_MODEL", "gpt-5.4-mini")
_client = None


def client():
    global _client
    if _client is None:
        _client = OpenAI()
    return _client


def chat(messages, tools=None, tool_choice=None):
    """Returns (message, usage dict). Retries transient errors."""
    kw = {"model": MODEL, "messages": messages, "reasoning_effort": "none"}
    if tools:
        kw["tools"] = tools
        kw["tool_choice"] = tool_choice or "required"
    for attempt in range(5):
        try:
            t0 = time.time()
            r = client().chat.completions.create(**kw)
            u = r.usage
            usage = {"input": u.prompt_tokens, "output": u.completion_tokens,
                     "ms": int((time.time() - t0) * 1000)}
            return r.choices[0].message, usage
        except Exception as e:  # rate limits, timeouts
            if attempt == 4:
                raise
            time.sleep(2 ** attempt)


def fn(name, description, properties, required=None):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": properties,
                       "required": required or list(properties), "additionalProperties": False}}}


def args_of(call):
    try:
        return json.loads(call.function.arguments or "{}")
    except ValueError:
        return {}
