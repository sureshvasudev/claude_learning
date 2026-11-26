# F1. Applications and Integration

**Exam:** Claude Certified Developer, Foundations (CCDV-F) · **Domain 2, 20% of scored items** (the biggest domain) · **Study dates:** Nov 27 to 29

> **What the exam tests here (from the guide).** (1) Messages API mechanics: message structure, tool use, streaming, vision, thinking, prompt caching, structured output, stop reasons, and realtime vs batch. (2) Application boundary and surface behaviour: how Claude reads instructions on different surfaces, what crosses the application boundary, schema and session decisions. (3) Configuration and SDLC: CLAUDE.md, settings.json, model version pinning, prompt versioning, plugin dependencies, CI. (4) Integration resilience: streaming terminal events, retry logic that tells Anthropic's error classes apart, and multi-format ingestion through the Files API.

## How to use this PDF

- Do the 8 use cases in order. Each one starts from an empty file and adds one idea. Together they become the core of your capstone, the **ShopKart Order Support Assistant**, a support bot for an imaginary online shop.
- Solutions are deliberately not included. Each use case gives you a goal, tasks, hints, and a **Done when** check. If you get stuck for more than 30 minutes, send me what you have and where you are stuck, and I will give you a nudge, not the full answer.
- Each use case ends with **Reflect** questions. Answer them in a few lines in a `NOTES.md` file. These are exactly the judgement calls the exam asks about.
- Read the **Reference note** at the end after use case 3 and again before the quiz.
- Suggested split: Nov 27 use cases 1 to 3, Nov 28 use cases 4 to 6, Nov 29 use cases 7 and 8, then the quiz.

## Setup (about 1 hour)

1. Create an account at the Claude Console (platform.claude.com), add about $10 of credit, and create an API key in a workspace called `dev`.
2. Store the key only as an environment variable, never in code or Git:
    - Windows PowerShell: `setx ANTHROPIC_API_KEY "sk-ant-..."` then open a new terminal
    - macOS or Linux: add `export ANTHROPIC_API_KEY=sk-ant-...` to your shell profile
3. Create the project:

```
mkdir shopkart-assistant && cd shopkart-assistant
python -m venv .venv
.venv\Scripts\activate          (Windows)   or   source .venv/bin/activate
pip install anthropic pydantic pytest
git init
echo ".venv/" >> .gitignore
echo ".env" >> .gitignore
```

4. Pick a model ID for practice and keep it in one place (you will move it to a config file in use case 8):

```
# config.py
MODEL = "claude-haiku-5-5"    # cheapest current model: fine for every F1 exercise
# MODEL = "claude-opus-5-5"   # flagship model, if you want to compare quality
```

> **Cost check.** With Claude Haiku 5.5 ($0.10 per million input tokens, $0.50 per million output tokens), all of F1 should cost well under $1. Always print `response.usage` while learning, so you build a feel for token counts.

---

## Use case 1: Your first call, taken apart

**Scenario.** Before writing any feature, you need to know exactly what the API returns, because most exam questions in this domain are about reading a request or a response correctly.

**Tasks**

1. Write `uc1_first_call.py` that creates a client with `anthropic.Anthropic()` (no key argument) and sends one user message: "In one sentence, what does an order tracking number do?"
2. Print the whole response as JSON with `response.model_dump_json(indent=2)`.
3. Label every top-level field in your notes: `id`, `type`, `role`, `model`, `content`, `stop_reason`, `stop_sequence`, `usage`.
4. Print only the text by looping over `response.content` and checking `block.type == "text"`.
5. Run it again with `max_tokens=10`. Record the new `stop_reason`.
6. Run it with `stop_sequences=["."]`. Record `stop_reason` and `stop_sequence`.

**Hints**

- `max_tokens` is required. Leaving it out is a 400 error, not a default.
- `content` is a **list of blocks**, not a string. Depending on settings it can hold `thinking`, `text`, and `tool_use` blocks.

**Done when** you can explain every field in the printed JSON and you have seen three different stop reasons: `end_turn`, `max_tokens`, `stop_sequence`.

**Reflect**

- Why is `response.content[0].text` a bug waiting to happen?
- You never passed your API key in code. How did the SDK find it, and why is that better?

## Use case 2: Multi-turn chat with a system prompt

**Scenario.** ShopKart wants a terminal chat for support staff to test the assistant's tone.

**Tasks**

1. Write `uc2_chat.py`: a loop that reads a line from the user, sends the conversation, and prints the reply.
2. Write a system prompt in `prompts/system_v1.md`: the assistant works for ShopKart, is polite and brief, never promises refunds, and asks for an order ID when it needs one. Load it from the file and pass it as the top-level `system` parameter.
3. Keep the history yourself in a `messages` list. After each reply, append `{"role": "assistant", "content": response.content}` (the whole content list, not just the text).
4. Add commands: `/reset` clears the history, `/tokens` prints input and output tokens for the last call and the running total.
5. Have a 6-turn conversation where turn 1 mentions "my order is SK-10442" and turn 5 asks "what was my order number again?"

**Hints**

- The API is **stateless**. It remembers nothing between calls. Everything the model knows is what you send in that request.
- The first message must be `user`, and roles must alternate. Try breaking that rule once to see the 400 error message.

**Done when** the assistant recalls SK-10442 at turn 5, and your `/tokens` output shows input tokens growing every turn.

**Reflect**

- Why does turn 6 cost more than turn 1 even if your question is shorter?
- Where should the system prompt live: in your server, in the browser, or in the messages list? What could go wrong with each?
- The same question asked in claude.ai and in your app can get different answers. Give two reasons.

## Use case 3: Streaming done right

**Scenario.** Long answers feel slow, so the team turns on streaming. This is where Sample Question 1 in the exam guide comes from.

**Tasks**

1. Version A, the helper: use `with client.messages.stream(...) as stream:` and print `stream.text_stream` as it arrives. After the loop, call `stream.get_final_message()` and print its `stop_reason` and `usage`.
2. Version B, raw events: call `client.messages.create(..., stream=True)` and print the `type` of every event you receive, in order, for one short answer.
3. In version B, build the answer yourself:
    - append text only from `content_block_delta` events whose delta type is `text_delta`
    - read `stop_reason` from the `message_delta` event
    - treat **`message_stop`** as the end of the response
4. If `stop_reason == "max_tokens"`, print `[Answer cut off: output limit reached]` instead of pretending the answer is complete. Test it with `max_tokens=60` and "Explain our returns process in detail."
5. Write down the full event order you observed.

**Hints**

- `content_block_stop` ends **one block**, not the message. A response can have several blocks.
- You may also see `ping` events. Ignore them, but do not crash on them.
- An `error` event can arrive in the middle of a stream (for example `overloaded_error`). Decide what your code should do with the partial text.

**Done when** version B prints the same text as version A, and a truncated answer is clearly flagged.

**Reflect**

- In Sample Question 1, why is "increase max_tokens" (option A) not the best fix?
- What should a UI show when a stream fails halfway?

---

## Use case 4: Images, PDFs, and the Files API

**Scenario.** Customers send photos of receipts and PDF invoices when they ask for refunds.

**Tasks**

1. Take a phone photo of any real receipt (or make one in Paint or Word and export as PNG). Send it as a base64 `image` block, placed **before** a text block asking for merchant, date, and total.
2. Make a one-page PDF invoice (Word, then Save as PDF). Send it as a base64 `document` block and ask for the invoice number and line items.
3. Now upload the same PDF once with the Files API (`client.files.upload(...)`) and reference it by `file_id` in a `document` block. Ask two different questions in two separate requests without re-uploading.
4. Break it on purpose: send your PNG but label it `image/jpeg`. Record the error class and message.
5. Print `usage.input_tokens` for the image request and the PDF request. Which one is bigger, and why?

**Hints**

- Image blocks use `"source": {"type": "base64", "media_type": "image/png", "data": ...}`. The base64 string must not contain newlines.
- A file uploaded with the Files API stays until you delete it. Clean up with `client.files.delete(file_id)`.
- The Files API is not available on every cloud platform (for example Amazon Bedrock or Google Vertex AI). Keep that in mind for platform parity questions.

**Done when** you get correct fields from both the image and the PDF, and you have reused one `file_id` across two requests.

**Reflect**

- When would you choose base64, a URL, or the Files API?
- An integration "works on the first-party API but fails on another cloud platform" when ingesting PDFs. What is the first thing you check?

## Use case 5: Structured output that never breaks your code

**Scenario.** Support emails must become a structured ticket so downstream code can route them.

**Tasks**

1. Write 10 test emails in `data/emails.txt`. Make at least 4 of them messy: no order ID, two order IDs, mixed Hindi and English, an angry rant, and one that is not about an order at all.
2. Define a Pydantic model:

```
class Ticket(BaseModel):
    order_id: Optional[str]        # None if not present: never invented
    intent: Literal["status", "refund", "cancel", "complaint", "other"]
    customer_name: Optional[str]
    urgent: bool
```

3. Naive version: ask for "JSON only" in the prompt and parse with `json.loads`. Count how many of the 10 fail or break your schema.
4. Strict version: use `client.messages.parse(..., output_format=Ticket)` and read `response.parsed_output`. Count failures again.
5. Add business validation that the schema cannot do: `order_id` must match `SK-\d{5}`; if not, set it to None and log a warning.

**Hints**

- Schema validity is not the same as correctness. A valid `order_id` can still be invented. Your prompt must say "use null when not present".
- Assistant-message prefill (starting the reply with `{`) is not supported on current models. Structured outputs replace that old trick.

**Done when** the strict version gives you 10 out of 10 valid `Ticket` objects and your validator catches any invented order IDs.

**Reflect**

- Why is structured output better than "please answer in JSON", and what does it still not guarantee?
- Where else could you get strict JSON? (Look up `strict: true` on a tool definition.)

---

## Use case 6: A resilient client

**Scenario.** In production, calls sometimes fail. Your job is a wrapper that retries the right failures and fails fast on the wrong ones. This is the Integration Resilience objective.

**Tasks**

1. Write `claude_client.py` with a function `ask(messages, **kwargs)` used by all later code.
2. Create the client with `max_retries=0` so you can see raw failures, then add your own policy:
    - retry with exponential backoff plus jitter, at most 4 attempts: rate limit (429), overloaded (529), other 5xx, connection errors, timeouts
    - honour the `retry-after` header when the response has one
    - never retry: 400 invalid request, 401 authentication, 403 permission, 404 not found, 413 too large
3. Trigger each failure for real and record the exception class:
    - wrong key, for example `Anthropic(api_key="bad")` (401)
    - model `"claude-does-not-exist"` (404)
    - `max_tokens=-5` (400)
    - `timeout=0.001` (timeout)
4. Rate limits and overload are hard to trigger on purpose. Simulate them: write a tiny local HTTP server with Python's `http.server` that returns 429 twice and then a valid response, and point the client at it with `base_url="http://localhost:8080"`. Do the same with 529.
5. Write pytest tests proving: a 429 is retried, a 400 is raised immediately, and the wait time grows each attempt.

**Hints**

- Catch the most specific classes first: `anthropic.NotFoundError`, `anthropic.RateLimitError`, then `anthropic.APIStatusError`, then `anthropic.APIConnectionError`. `APITimeoutError` is a kind of connection error.
- The SDK already retries some errors twice by default. Know that, so you do not end up retrying 4 times 3 times.
- A **refusal is not an error**: it comes back as HTTP 200 with `stop_reason: "refusal"`. Retrying it is wasteful.

**Done when** your tests pass and you can say, for each error class, retry or not and why.

**Reflect**

- Your logs show a 429 that is caused by a monthly spend limit. Should you retry it?
- Why is "retry everything 5 times" a cost problem as well as a correctness problem?

## Use case 7: Batch processing

**Scenario.** Every night ShopKart wants a one-line summary and a sentiment label for the day's product reviews. Nobody waits for the result, so it does not need to be realtime.

**Tasks**

1. Create `data/reviews.csv` with 50 short reviews (write 10 yourself and ask Claude once to write 40 more varied ones).
2. Submit all 50 as one batch with `client.messages.batches.create(requests=[...])`. Use the review ID as `custom_id`.
3. Poll `client.messages.batches.retrieve(batch_id)` every 60 seconds until `processing_status == "ended"`.
4. Read results with `client.messages.batches.results(batch_id)`. Handle all four result types: `succeeded`, `errored`, `canceled`, `expired`. Write the results to `data/review_summaries.csv` joined by `custom_id`.
5. Use the usage numbers to compare what this cost against 50 realtime calls.

**Hints**

- Results can come back in **any order**. Never match them to inputs by position.
- Batches cost 50% of normal price. Most finish within an hour, the maximum is 24 hours, and results stay available for 29 days.
- A batch request cannot stream.

**Done when** your CSV has 50 rows matched correctly by ID, and you have a cost comparison.

**Reflect.** Decide batch or realtime for each, with one reason: (a) a chat reply to a customer, (b) re-tagging 200,000 old tickets, (c) a weekly report generated at 2 a.m., (d) an agent that must answer while the user waits on the phone.

---

## Use case 8: Configuration, versioning, and CI

**Scenario.** Your teammate changed the system prompt on Friday and answers got worse over the weekend. Nobody can tell which prompt or model produced which answer. Fix the process.

**Tasks**

1. Move settings into `config/dev.yaml` and `config/prod.yaml`: model ID, `max_tokens`, prompt file, prompt version. Load the right file using an `APP_ENV` environment variable.
2. Pin the model: put the exact model ID in config, never something like "latest". Write in your notes what must happen before you change it (hint: a regression evaluation, which you will build in F7).
3. Version prompts: rename to `prompts/system_v1.md`, create `system_v2.md` with one change, and log `model`, `prompt_version`, `request id`, and `usage` with every call.
4. Add a `CLAUDE.md` file at the repo root describing the project, how to run tests, and coding rules. This is the file Claude Code reads for project instructions. You will go deeper in F6.
5. Add `.github/workflows/smoke.yml`: on every pull request, install dependencies and run one pytest test that makes a real call with a tiny prompt. Store the key as a GitHub Actions secret, using a **separate CI key**, not your personal one.
6. Push to GitHub and confirm the workflow passes.

**Hints**

- A config change affects only the environments that load that file. Be ready to answer "which environments change if I edit X?"
- Secrets never go in YAML, CLAUDE.md, or workflow files. Use `${{ secrets.ANTHROPIC_API_KEY }}`.

**Done when** CI is green on GitHub, and your log line shows model, prompt version, and token usage for each call.

**Reflect**

- Which file would you edit to change (a) the model in production only, (b) the instructions Claude Code follows in this repo, (c) the key CI uses?
- Why is pinning the model ID and versioning prompts part of reliability, not just tidiness?

---

## Reference note: Applications and Integration

### Request anatomy (`POST /v1/messages`)

- Required: `model`, `max_tokens`, `messages`.
- `messages` is a list of `{role, content}`. Roles are `user` and `assistant`, it starts with `user`, and roles alternate.
- `system` is a **top-level** parameter, not a message. It carries the operator's instructions.
- `content` can be a string or a list of blocks: `text`, `image`, `document`, `tool_use`, `tool_result`, `thinking`.
- Other common fields: `tools`, `tool_choice`, `stop_sequences`, `thinking`, `output_config` (holds `effort` and structured output `format`), `metadata`, `cache_control`.
- The API is **stateless**: your app stores and resends history. Input tokens grow with every turn.

### Response anatomy

- `id`, `type: "message"`, `role: "assistant"`, `model`, `content` (list of blocks), `stop_reason`, `stop_sequence`, `usage`.
- `usage` holds `input_tokens`, `output_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`.
- Always loop over `content` and check `block.type`. Never assume `content[0]` is text.
- To continue a conversation, append the **whole** `response.content` as the assistant turn. This keeps tool and thinking blocks intact.

### Stop reasons and what to do

| stop_reason | Meaning | Correct handling |
| --- | --- | --- |
| `end_turn` | Model finished naturally | Use the answer |
| `max_tokens` | Hit your output limit | Flag as truncated; raise the limit or continue. Do not retry the same request |
| `stop_sequence` | Hit one of your stop strings | Check `stop_sequence` |
| `tool_use` | Model wants a tool run | Run the tool, send `tool_result` back (F3) |
| `pause_turn` | A long server-tool turn paused | Send the response back to let it continue |
| `refusal` | Model declined for safety | HTTP 200, not an error. Route to a safety path; read `stop_details` |

### Streaming

- Event order: `message_start`, then for each block `content_block_start`, many `content_block_delta`, `content_block_stop`; then `message_delta` (holds `stop_reason` and final usage); then **`message_stop`**.
- `message_stop` is the terminal event. `content_block_stop` only closes one block.
- Delta types: `text_delta`, `input_json_delta` (tool arguments), `thinking_delta`.
- `ping` events may appear; `error` events can arrive mid-stream (for example `overloaded_error`).
- SDK helpers: `client.messages.stream()`, `stream.text_stream`, `stream.get_final_message()`.
- Use streaming for long outputs and large `max_tokens`. It improves perceived latency and avoids HTTP timeouts.

### Vision, PDFs, and the Files API

- `image` block sources: `base64`, `url`, or `file`. Media types: JPEG, PNG, GIF, WebP. Put images before the question.
- `document` block for PDFs and text. Requests are capped at 32 MB.
- Files API: upload once, reference by `file_id` in many requests. Files persist until deleted. Not available on every cloud platform.
- The block type must match the file type: an `image` block for images, a `document` block for PDF and text.
- Images and PDF pages cost input tokens. Check `usage` to see how many.

### Structured output

- `output_config.format` with a JSON schema, or the SDK helper `client.messages.parse(output_format=PydanticModel)`, which gives `response.parsed_output`.
- `strict: true` on a tool definition guarantees tool arguments match its schema.
- It guarantees **shape**, not **truth**. Still validate business rules, and tell the model to use null for missing values.
- Assistant prefill is not supported on current models. Use structured outputs or instructions instead.
- Citations cannot be combined with `output_config.format` in the same request.

### Thinking, effort, and caching (preview; full detail in F5)

- Current models use adaptive thinking (`thinking: {"type": "adaptive"}`). The old fixed `budget_tokens` form is rejected by the newest models.
- `output_config.effort` (`low`, `medium`, `high`, `xhigh`, `max`) trades depth against tokens and latency.
- Pass thinking blocks back unchanged in later turns.
- Prompt caching is a prefix match over `tools`, then `system`, then `messages`. Put stable content first and check `cache_read_input_tokens`.

### Errors: retry or not

| HTTP | Type | Retry? |
| --- | --- | --- |
| 400 | `invalid_request_error` | No: fix the request |
| 401 | `authentication_error` | No: fix the key |
| 403 | `permission_error` | No |
| 404 | `not_found_error` (often a bad model ID) | No |
| 413 | `request_too_large` | No: shrink the input |
| 429 | `rate_limit_error` | Yes, with backoff and `retry-after` (not when it is a spend cap) |
| 500 | `api_error` | Yes, with backoff |
| 529 | `overloaded_error` | Yes, with backoff; consider a fallback model |
| none | connection error or timeout | Yes, with backoff |

- The Python SDK retries connection errors, 408, 409, 429, and 5xx twice by default. Change with `max_retries`.
- Exceptions: `BadRequestError`, `AuthenticationError`, `PermissionDeniedError`, `NotFoundError`, `RateLimitError`, `InternalServerError`, `APIConnectionError`, `APITimeoutError`. Catch the most specific first.
- Retrying deterministic failures (400, `max_tokens`, `refusal`) wastes money and never succeeds.

### Realtime vs batch

- Message Batches API: 50% cheaper, asynchronous, most batches finish within 1 hour, 24 hours at most, results kept 29 days, up to 100,000 requests per batch.
- Results arrive in any order: match by `custom_id`.
- Choose batch when nobody is waiting. Choose realtime for interactive or agentic work.

### Application boundary and surfaces

- What crosses the boundary is exactly what your app sends: system prompt, history, documents, tool results. The model knows nothing else about your users.
- Keep system prompts, API keys, and business logic on your server. Never call the API directly from browser or mobile code.
- Treat user text, uploaded files, and tool results as **untrusted data**, not instructions (F8 covers injection).
- Session state (history, user identity, order context) lives in your app and you decide what to send each turn.
- Different surfaces behave differently: claude.ai and the mobile apps add their own system prompt and features; the API gives you only what you send; Claude Code reads CLAUDE.md and settings files.

### Configuration and SDLC

- Pin an exact model ID in config per environment. Run regression evals before changing it.
- Version prompts like code: in Git, with an ID logged on every call, so any output can be traced back.
- `CLAUDE.md` holds instructions Claude Code reads for a project. `settings.json` holds Claude Code permissions, environment variables, and hooks. Precedence and scopes are covered in F6.
- Plugins can depend on other components (Skills, MCP servers). Pin their versions too.
- CI: run tests and evals on every pull request with a separate, least-privileged CI key stored as a secret.
- Know which environments a config change touches: a change in `prod.yaml` should not affect dev, and a change in a shared file affects all.

### Azure OpenAI to Claude: quick mapping

| Azure OpenAI | Claude API | Watch out for |
| --- | --- | --- |
| Chat Completions | Messages API | System prompt is a separate `system` field, not a message |
| `choices[0].message.content` (string) | `content` (list of blocks) | Loop over blocks by type |
| `finish_reason` | `stop_reason` | Values differ: `end_turn`, `max_tokens`, `tool_use`, `refusal` |
| Deployment name | Model ID | Pin the exact ID in config |
| `max_tokens` optional | `max_tokens` required | Missing it is a 400 |
| Content filter result | `stop_reason: "refusal"` (HTTP 200) | Do not treat it as a transport error |
| Azure Batch API | Message Batches API | 50% discount, match by `custom_id` |
| Azure Key Vault | Server-side env vars or a secrets manager | Never ship keys to clients |

Claude is also available on Microsoft Foundry, Amazon Bedrock, and Google Vertex AI. Features are not identical across platforms, so check availability before you design around one.

### Exam traps for this domain

- "Treat the first `content_block_stop` as the end": wrong. Use `message_stop` and read `stop_reason`.
- "Retry whenever the answer is short": wrong. A `max_tokens` stop is deterministic.
- "One retry policy for every error": wrong. Separate 429/529/5xx (retry) from 4xx (fix).
- "Put the API key in the mobile app and restrict it": wrong. Proxy through your server.
- "Increase max_tokens" is often a partial fix that hides the real defect.
- Results from a batch are not in input order.

## What to send me when you finish F1

1. Your repo (GitHub link, or zip the folder without `.venv`).
2. `NOTES.md` with your Reflect answers for all 8 use cases.
3. Screenshots or pasted output for: the stream event order (use case 3), the error classes you triggered (use case 6), and the green CI run (use case 8).
4. Anything you found confusing.

I will review your work against the exam objectives, then give you 10 scenario questions in exam style for this section.
