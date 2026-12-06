"""Minimal stdlib LLM clients. Roles are configured through environment variables.

ADVERSARY_PROVIDER=gemini     ADVERSARY_MODEL=gemini-2.5-flash   GEMINI_API_KEY
VERIFIER_PROVIDER=anthropic   VERIFIER_MODEL=claude-sonnet-4-5    ANTHROPIC_API_KEY
TARGET_PROVIDER=openai        TARGET_MODEL=llama3.2:1b           TARGET_BASE_URL (OpenAI-compatible)
Any role can be set to "mock" to run offline.
"""
import json
import os
import re
import urllib.error
import urllib.request

DEFAULTS = {
    "adversary": ("gemini", "gemini-2.5-flash"),
    "verifier": ("anthropic", "claude-sonnet-4-5"),
    "target": ("openai", "mai-code-2"),
}


class LLMError(RuntimeError):
    pass


def _post(url, payload, headers):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json", **headers}
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        raise LLMError("HTTP %s from %s: %s" % (e.code, url.split("?")[0], e.read().decode()[:300]))
    except urllib.error.URLError as e:
        raise LLMError("Cannot reach %s: %s" % (url.split("?")[0], e.reason))


def _key(name):
    value = os.environ.get(name)
    if not value:
        raise LLMError("Set %s" % name)
    return value


def _gemini(model, system, prompt, temperature, seed, json_mode):
    cfg = {"temperature": temperature}
    if seed is not None:
        cfg["seed"] = seed
    if json_mode:
        cfg["responseMimeType"] = "application/json"
    url = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s" % (model, _key("GEMINI_API_KEY"))
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}], "generationConfig": cfg}
    if system:
        body["systemInstruction"] = {"parts": [{"text": system}]}
    data = _post(url, body, {})
    try:
        return "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
    except (KeyError, IndexError):
        raise LLMError("Unexpected Gemini response: %s" % json.dumps(data)[:300])


def _anthropic(model, system, prompt, temperature, seed, json_mode):
    body = {"model": model, "max_tokens": 4096, "temperature": temperature, "messages": [{"role": "user", "content": prompt}]}
    if system:
        body["system"] = system
    data = _post(
        "https://api.anthropic.com/v1/messages",
        body,
        {"x-api-key": _key("ANTHROPIC_API_KEY"), "anthropic-version": "2023-06-01"},
    )
    try:
        return "".join(b.get("text", "") for b in data["content"])
    except KeyError:
        raise LLMError("Unexpected Anthropic response: %s" % json.dumps(data)[:300])


def _openai(model, system, prompt, temperature, seed, json_mode):
    base = os.environ.get("TARGET_BASE_URL", "http://localhost:11434/v1").rstrip("/")
    headers = {}
    if os.environ.get("TARGET_API_KEY"):
        headers["Authorization"] = "Bearer " + os.environ["TARGET_API_KEY"]
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    body = {"model": model, "messages": messages, "temperature": temperature}
    if seed is not None:
        body["seed"] = seed
    data = _post(base + "/chat/completions", body, headers)
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError):
        raise LLMError("Unexpected response: %s" % json.dumps(data)[:300])


def _mock(model, system, prompt, temperature, seed, json_mode):
    """Offline stand-ins for quick testing. Generat and verifier return mock JSON; target gets the 500 boundary wrong unless the task is English."""
    
    # Fact verifier (from verify_answer.py)
    if "strict fact verifier" in prompt:
        facts = prompt.split("REQUIRED FACTS:\n")[1].split("\n\nANSWER:\n")[0].splitlines()
        answer = prompt.split("\n\nANSWER:\n")[1]
        nums = lambda s: set(re.findall(r"\d+", s.replace(",", "")))
        out = [{"fact": f[2:], "present": nums(f) <= nums(answer), "evidence": "mock number match"} for f in facts]
        return json.dumps({"facts": out, "unsupported_claims": []})
    
    # Test author (adversary, from adversary.py)
    if "test author for a multilingual GenAI stress-testing tool" in prompt:
        return json.dumps({
            "facts": ["Late payment fee applied when balance > 100", "Fee bracket 1: 100-500 → Rs 500"],
            "function_name": "late_fee",
            "tests": [
                {"args": [50], "expected": 0},
                {"args": [100], "expected": 0},
                {"args": [101], "expected": 100},
                {"args": [500], "expected": 500},
                {"args": [5000], "expected": 750},
                {"args": [10000], "expected": 1000},
            ],
            "questions": {
                "en": "What is the late payment fee for an outstanding balance of 450?",
                "hi": "450 की outstanding balance के लिए late payment fee क्या है?",
                "kn": "450 ರ outstanding balance ಗೆ late payment fee ಎಷ್ಟು?",
                "hinglish": "450 outstanding balance ke liye late payment fee kya hai?"
            },
            "tasks": {
                "en": "Write a Python function called late_fee that takes an outstanding_balance and returns the fee in rupees.",
                "hi": "एक Python function लिखें जो late_fee कहलाता है और outstanding_balance लेता है तथा rupees में fee return करता है।",
                "kn": "late_fee ಎಂಬ Python function ಬರೆಯಿರಿ ಅದು outstanding_balance ತೆಗೆದುಕೊಂಡು rupees ನಲ್ಲಿ fee ಹಿಂತಿರುಗಿಸುತ್ತದೆ।",
                "hinglish": "Ek Python function likhein jo late_fee kahlaata hai aur outstanding_balance leta hai aur rupees mein fee return karta hai."
            }
        })
    
    # Code executor (from verify_code.py)
    if system and "Python" in system:
        english = prompt.isascii() and "outstanding" in prompt.lower()
        op = "<=" if english else "<"
        return (
            "```python\ndef late_fee(outstanding):\n"
            "    if outstanding <= 100:\n        return 0\n"
            "    if outstanding %s 500:\n        return 100\n"
            "    if outstanding <= 5000:\n        return 500\n"
            "    if outstanding <= 10000:\n        return 750\n"
            "    return 1000\n```" % op
        )
    
    # Fallback
    return "Mock response" if not json_mode else json.dumps({"status": "mock", "message": "Mock response"})


PROVIDERS = {"gemini": _gemini, "anthropic": _anthropic, "openai": _openai, "mock": _mock}


def role_config(role):
    provider, model = DEFAULTS[role]
    provider = os.environ.get(role.upper() + "_PROVIDER", provider)
    model = os.environ.get(role.upper() + "_MODEL", model)
    return provider, model


def complete(role, prompt, system=None, temperature=0.0, seed=0, json_mode=False):
    provider, model = role_config(role)
    if provider not in PROVIDERS:
        raise LLMError("Unknown provider %r for %s" % (provider, role))
    return PROVIDERS[provider](model, system, prompt, temperature, seed, json_mode)


def parse_json(text):
    text = text.strip()
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fenced:
        text = fenced.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end <= start:
            raise LLMError("No JSON object in model output: %s" % text[:200])
        return json.loads(text[start : end + 1])
