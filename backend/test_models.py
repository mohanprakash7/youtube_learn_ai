import time
import os
import sys
from dotenv import load_dotenv
from google import genai

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
API_KEY = os.getenv("GEMINI_API_KEY")

MODELS_TO_TEST = [
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-3.1-flash-lite",
    "gemini-3-flash",
    "gemini-3.1-pro",
]

TEST_PROMPT = "Reply with only the word: OK"

def test_model(client, model_name):
    try:
        start = time.time()
        response = client.models.generate_content(
            model=model_name,
            contents=TEST_PROMPT,
        )
        elapsed = time.time() - start
        text = (response.text or "").strip()
        return {
            "status": "OK",
            "time_s": round(elapsed, 2),
            "output": text,
        }
    except Exception as e:
        return {
            "status": "FAIL",
            "time_s": None,
            "output": str(e),
        }

def main():
    if not API_KEY:
        print("ERROR: No GEMINI_API_KEY found in .env")
        sys.exit(1)

    client = genai.Client(api_key=API_KEY)

    print(f"{'Model':<30} {'Status':<8} {'Time':<8} Detail")
    print("-" * 80)

    results = []
    for model in MODELS_TO_TEST:
        result = test_model(client, model)
        results.append((model, result))
        time_s = f"{result['time_s']}s" if result['time_s'] else "-"
        detail = result['output'][:60] if result['status'] == "FAIL" else result['output']
        print(f"{model:<30} {result['status']:<8} {time_s:<8} {detail}")

    print("\n" + "=" * 80)
    working = [(m, r) for m, r in results if r['status'] == "OK"]
    if working:
        best = min(working, key=lambda x: x[1]['time_s'])
        print(f"\nBest model: {best[0]} ({best[1]['time_s']}s)")
        cheapest_order = ["gemini-3.1-flash-lite", "gemini-2.5-flash-lite",
                          "gemini-2.5-flash", "gemini-3-flash",
                          "gemini-2.5-pro", "gemini-3.1-pro"]
        for m in cheapest_order:
            for name, r in working:
                if name == m:
                    print(f"  - {name} ({r['time_s']}s)")
                    break
    else:
        print("\nNo models working. Check API key and quota.")

if __name__ == "__main__":
    main()
