import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from flask import Flask, render_template, request

load_dotenv()

app = Flask(__name__)
BASE_DIRECTORY = Path(__file__).parent
RESULTS_DIRECTORY = BASE_DIRECTORY / "Results"
DEFAULT_MODEL = "google/gemma-4-26b-a4b-it:free"
DEFAULT_QUERY = "what is the top 4 places to visit in the world"


def next_results_file():
    RESULTS_DIRECTORY.mkdir(exist_ok=True)
    response_index = 1
    while True:
        results_file = RESULTS_DIRECTORY / f"response_{response_index:03d}.md"
        if not results_file.exists():
            return results_file
        response_index += 1


def save_response(model, query, response, answer):
    results_file = next_results_file()
    markdown = f"""# OpenRouter Response

## Request

- Model: `{model}`
- Query: {query}

## Status

- HTTP status: `{response.status_code}`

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
    return results_file


@app.route("/", methods=["GET", "POST"])
def index():
    model = DEFAULT_MODEL
    query = DEFAULT_QUERY
    answer = None
    error = None
    output_file = None

    if request.method == "POST":
        model = request.form.get("model", "").strip() or DEFAULT_MODEL
        query = request.form.get("query", "").strip() or DEFAULT_QUERY
        api_key = os.environ.get("OPENROUTER_API_KEY")

        if not api_key:
            error = "OPENROUTER_API_KEY was not found. Add it to .env before submitting."
        else:
            try:
                response = requests.post(
                    url="https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={
                        "model": model,
                        "messages": [{"role": "user", "content": query}],
                    },
                    timeout=90,
                )
                response_data = response.json()
                answer = response_data["choices"][0]["message"]["content"]
            except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as exception:
                answer = "The response did not contain a model answer. See the saved raw response for details."
                error = str(exception)

            if "response" in locals():
                output_file = save_response(model, query, response, answer)
                if response.status_code >= 400 and not error:
                    error = f"OpenRouter returned HTTP {response.status_code}."

    return render_template(
        "index.html",
        model=model,
        query=query,
        answer=answer,
        error=error,
        output_file=output_file,
    )


if __name__ == "__main__":
    app.run(debug=True)
