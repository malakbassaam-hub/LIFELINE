#!/usr/bin/env python3
"""List models available to GEMINI_API_KEY without placing the key in the URL."""
import json
import os
import sys
import urllib.error
import urllib.request


def main() -> int:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        print("BLOCKED: GEMINI_API_KEY is not set")
        return 2
    model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    request = urllib.request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models",
        headers={"x-goog-api-key": key},
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        try:
            response_body = json.loads(error.read().decode("utf-8"))
            detail = response_body.get("error", {}).get("message", "")
        except (ValueError, AttributeError):
            detail = ""
        detail = str(detail).replace(key, "[REDACTED]")[:300]
        print(f"BLOCKED at ListModels: HTTP {error.code}" + (f": {detail}" if detail else ""))
        return 1
    except (OSError, TimeoutError, ValueError) as error:
        detail = str(error).replace(key, "[REDACTED]")[:300]
        print(f"BLOCKED at ListModels: {type(error).__name__}: {detail}")
        return 1

    supported = {
        entry.get("name", "").removeprefix("models/")
        for entry in data.get("models", [])
        if "generateContent" in entry.get("supportedGenerationMethods", [])
    }
    print(f"ListModels OK; {len(supported)} model(s) support generateContent.")
    if model not in supported:
        print(f"Selected model is not listed for generateContent: {model}")
        return 1
    print(f"Selected model is available for generateContent: {model}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
