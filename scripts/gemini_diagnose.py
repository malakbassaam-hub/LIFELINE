#!/usr/bin/env python3
"""Diagnose Gemini API connectivity and list available models."""
import os, sys, json, urllib.request, urllib.error

def list_models(api_key: str) -> None:
    """List all available models supporting generateContent."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        req = urllib.request.Request(url, method='GET')
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode())
            print(f"HTTP {r.status} - Available models:")
            for m in data.get('models', []):
                name = m.get('name', '').replace('models/', '')
                display = m.get('displayName', '')
                methods = m.get('supportedGenerationMethods', [])
                if 'generateContent' in methods:
                    print(f"  ✓ {name} ({display}) - {methods}")
                else:
                    print(f"  ✗ {name} ({display}) - {methods} [no generateContent]")
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code}: {e.read().decode()}")
    except Exception as e:
        print(f"Error: {e}")

def test_generate_content(api_key: str, model: str) -> None:
    """Test generateContent endpoint with a specific model."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    body = {"contents": [{"parts": [{"text": "Hello, respond with JSON: {\"test\": \"ok\"}"}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    try:
        req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"}, method='POST')
        with urllib.request.urlopen(req, timeout=15) as r:
            data = json.loads(r.read().decode())
            print(f"HTTP {r.status} - {model} works!")
            print(f"Response: {json.dumps(data, indent=2)[:500]}")
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code} - {model}: {e.read().decode()[:300]}")
    except Exception as e:
        print(f"Error testing {model}: {e}")

if __name__ == "__main__":
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY not set in environment")
        sys.exit(1)
    
    print("=" * 60)
    print("GEMINI API DIAGNOSTIC")
    print("=" * 60)
    print(f"API Key: {api_key[:8]}...{api_key[-4:] if len(api_key) > 12 else '***'}")
    print()
    
    # List available models
    list_models(api_key)
    print()
    
    # Test known working models
    test_models = ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-1.0-pro"]
    print("Testing generateContent on known models:")
    for model in test_models:
        test_generate_content(api_key, model)
        print()
    
    print("=" * 60)
    print("DIAGNOSTIC COMPLETE")
    print("=" * 60)