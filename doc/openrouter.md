# AskLLM and OpenRouter Guide

This project demonstrates two ways to send a prompt to OpenRouter:

- `openrouter.py` is a small command-line client with a fixed prompt.
- `app.py` runs a Flask web page where the model and prompt can be changed before each request.

Both clients use the OpenAI-compatible chat-completions endpoint and save the complete HTTP response to the `Results` directory.

## How The Request Works

OpenRouter receives an authenticated `POST` request at:

```text
https://openrouter.ai/api/v1/chat/completions
```

The request contains two important pieces:

```json
{
  "model": "google/gemma-4-26b-a4b-it:free",
  "messages": [
    {"role": "user", "content": "Your question goes here"}
  ]
}
```

`model` identifies the model that should answer. `messages` is a conversation history. Each message has a `role`, such as `user`, and its `content`. This project sends one user message, but more messages can be added later to provide instructions or conversation context.

The API key is sent in the HTTP header:

```text
Authorization: Bearer YOUR_API_KEY
```

The key is read by Python and is never placed in the HTML form or returned to the browser.

## Prerequisites

Use Python 3 and install the packages from the project directory:

```powershell
cd C:\ProjectsVC\AI_Proj\AskLLM
python -m pip install flask requests python-dotenv
```

Create a file named `.env` in the project root:

```text
OPENROUTER_API_KEY=your-real-key
```

Use the actual key value without angle brackets and without the `Bearer` prefix. `python-dotenv` loads this file when either Python program starts. An existing `OPENROUTER_API_KEY` environment variable takes precedence over the value in `.env`.

Keep `.env` private. Add it to `.gitignore` before committing the project, and revoke a key immediately if it is exposed.

## Browser App

The Flask app displays a form with these defaults:

- Model: `google/gemma-4-26b-a4b-it:free`
- Query: `what is the top 4 places to visit in the world`

The values can be edited in the browser. Submitting the form sends a `POST` request to `/`. Flask reads the form values, calls OpenRouter on the server, displays the answer, and saves a Markdown record in `Results`.

Start the app:

```powershell
python .\app.py
```

Open `http://127.0.0.1:5000` in a browser. Leave the terminal running while using the page. Press `Ctrl+C` to stop Flask.

### Browser Request Flow

1. The browser sends `model` and `query` form fields to `/`.
2. Flask uses the submitted values, or falls back to the defaults when a field is empty.
3. `requests.post()` sends the model and prompt to OpenRouter with a 90-second timeout.
4. The app reads the answer from `choices[0].message.content`.
5. The answer, status code, request details, and raw response are rendered or saved.

If the key is missing, the app shows an error without calling OpenRouter. If the network request, JSON parsing, or answer extraction fails, the app shows a fallback message and preserves the raw response whenever a response object exists.

## Command-Line Client

Run the fixed-prompt client with:

```powershell
python .\openrouter.py
```

It asks the configured model:

```text
What the weather in hanoi vietnam now?
```

The script does not query a weather service. It asks a language model, so the answer is not guaranteed to be current or geographically accurate unless the selected model has access to live information.

The script then:

1. Checks that `OPENROUTER_API_KEY` exists.
2. Sends the prompt to OpenRouter.
3. Extracts `choices[0].message.content` when the response has the expected shape.
4. Creates `Results` beside the Python file if needed.
5. Selects the first unused name such as `response_001.md`.
6. Writes the status, model answer, and raw response as UTF-8 Markdown.

The command-line client does not set a request timeout. A stalled network request can therefore wait indefinitely; the Flask app uses a 90-second timeout.

## Response Files

Every saved file contains the model answer and a collapsible raw response section:

```text
Results\response_001.md
Results\response_002.md
Results\response_003.md
```

The three-digit index makes files sort in request order. Existing files are not overwritten. The next unused number is selected, so a missing number may be reused if an earlier result is deleted.

The raw response is useful when OpenRouter returns an error instead of a normal completion. It contains the HTTP response body, which can identify authentication, model, quota, or request-format problems.

## Troubleshooting

### `OPENROUTER_API_KEY` was not found

Confirm that `.env` is in `C:\ProjectsVC\AI_Proj\AskLLM` and contains the exact variable name:

```text
OPENROUTER_API_KEY=your-real-key
```

For a temporary PowerShell value, use:

```powershell
$env:OPENROUTER_API_KEY = "your-real-key"
python .\openrouter.py
```

To remove that session value and return to `.env`:

```powershell
Remove-Item Env:OPENROUTER_API_KEY
```

### HTTP `401`

The key is missing, invalid, expired, revoked, or not being loaded. Check the key source and make sure the `.env` value does not include `Bearer`.

### HTTP `400`, `404`, or `429`

Inspect the raw response in the saved Markdown file. These commonly indicate an invalid request, an unavailable model, or a rate/quota limit. Verify the model identifier in OpenRouter and try again after correcting the reported problem.

### The browser page does not open

Confirm that `python .\app.py` is still running and that the address is `http://127.0.0.1:5000`. If port 5000 is already in use, stop the other process or change the Flask `app.run()` configuration.

## Security Notes

- Never commit `.env` or put an API key in `templates`, JavaScript, CSS, or Markdown examples.
- Never paste a real key into documentation, screenshots, issues, or chat.
- Use placeholders such as `your-real-key` in examples.
- Treat saved raw responses as potentially sensitive because they may contain prompts or model output.
- Revoke and replace any key that has been exposed.
