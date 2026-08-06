import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("OPENROUTER_API_KEY")
if not api_key:
    raise RuntimeError("Set OPENROUTER_API_KEY in PowerShell before running this script.")

response = requests.post(
  url="https://openrouter.ai/api/v1/chat/completions",
  headers={
    "Authorization": f"Bearer {api_key}",
  },
  json={
    "model": "google/gemma-4-26b-a4b-it:free",
    "messages": [
      {
        "role": "user",
        "content": "What the weather in hanoi vietnam now?"
      }
    ]
  }
)

results_directory = Path(__file__).parent / "Results"
results_directory.mkdir(exist_ok=True)
response_index = 1
while True:
  results_file = results_directory / f"response_{response_index:03d}.md"
  if not results_file.exists():
    break
  response_index += 1

try:
    response_data = response.json()
    answer = response_data["choices"][0]["message"]["content"]
except (ValueError, KeyError, IndexError, TypeError):
    response_data = None
    answer = "The response did not contain a model answer. See the raw response below."

markdown = f"""# OpenRouter Response

## Status

- HTTP status: `{response.status_code}`
- Model: `google/gemma-4-26b-a4b-it:free`

## Answer

{answer}

<details>
<summary>Raw response.text</summary>

```json
{response.text}
```

</details>
"""

results_file.write_text(markdown, encoding="utf-8")
print(f"Response saved to {results_file}")