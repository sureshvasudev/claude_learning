import anthropic
from anthropic.types import MessageParam
from pathlib import Path

"""
Tasks
1 Write uc2_chat.py: a loop that reads a line from the user, sends the conversation, and prints the reply.
2 Write a system prompt in prompts/system_v1.md: the assistant works for ShopKart, is polite and brief, never promises refunds, and asks for an order ID when it needs one. Load it from the file and pass it as the top-level system parameter.
3 Keep the history yourself in a messages list. After each reply, append {"role": "assistant","content": response.content} (the whole content list, not just the text).
4 Add commands: /reset clears the history, /tokens prints input and output tokens for the last call and the running total.
5 Have a 6-turn conversation where turn 1 mentions "my order is SK-10442" and turn 5 asks "what was my order number again?"
"""

MODEL = "claude-haiku-5-5"

client = anthropic.Anthropic()

# 2 Write a system prompt in prompts/system_v1.md: the assistant works for ShopKart, is polite
# and brief, never promises refunds, and asks for an order ID when it needs one.
# Load it from the file and pass it as the top-level system parameter.
SYSTEM_PROMPT = (Path(__file__).parent / "prompts" / "system_v1.md").read_text(encoding="utf-8")

# 3 Keep the history yourself in a messages list.
messages: list[MessageParam] = []

# 4 (state) Token counts for the last call and the running total.
last_input_tokens = 0
last_output_tokens = 0
total_input_tokens = 0
total_output_tokens = 0

print("ShopKart assistant. Commands: /reset, /tokens, /quit")

# 1 A loop that reads a line from the user, sends the conversation, and prints the reply.
while True:
    user_input = input("\nYou: ").strip()
    if not user_input:
        continue

    if user_input == "/quit":
        break

    # 4 /reset clears the history.
    if user_input == "/reset":
        messages = []
        print("History cleared.")
        continue

    # 4 /tokens prints input and output tokens for the last call and the running total.
    if user_input == "/tokens":
        print(f"Last call  -> input: {last_input_tokens}, output: {last_output_tokens}")
        print(f"Running    -> input: {total_input_tokens}, output: {total_output_tokens}")
        continue

    # 1 Send the whole conversation, not just the latest line.
    messages.append({"role": "user", "content": user_input})

    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,  # 2 top-level system parameter
        messages=messages,
    )

    # 3 After each reply, append the whole content list, not just the text.
    messages.append({"role": "assistant", "content": response.content})

    # 4 Update token counts.
    last_input_tokens = response.usage.input_tokens
    last_output_tokens = response.usage.output_tokens
    total_input_tokens += last_input_tokens
    total_output_tokens += last_output_tokens

    # 1 Print the reply (text blocks only).
    for block in response.content:
        if block.type == "text":
            print(f"\nAssistant: {block.text}")

# 5 Have a 6-turn conversation where turn 1 mentions "my order is SK-10442" and
# turn 5 asks "what was my order number again?"
# This one is done by running the script and typing, for example:
#   Turn 1: Hi, my order is SK-10442 and it hasn't arrived yet.
#   Turn 2: When was it supposed to arrive?
#   Turn 3: Can I get a refund if it's late?
#   Turn 4: Okay, how do I contact support?
#   Turn 5: What was my order number again?
#   Turn 6: Thanks, bye!
# Turn 5 should answer SK-10442, because the full history is sent on every call.
# Try /tokens after each turn: input tokens grow because the history grows.
