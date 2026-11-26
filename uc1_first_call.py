import anthropic
from anthropic.types import Message
"""
Tasks
1 Write uc1_first_call.py that creates a client with anthropic.Anthropic() (no key argument)
and sends one user message: "In one sentence, what does an order tracking number do?"
2 Print the whole response as JSON with response.model_dump_json(indent=2).
3 Label every top-level field in your notes: id, type, role, model, content, stop_reason,
stop_sequence, usage.
4 Print only the text by looping over response.content and checking block.type == "text".
5 Run it again with max_tokens=10. Record the new stop_reason.
6 Run it with stop_sequences=["."]. Record stop_reason and stop_sequence.
"""

def print_content( response: Message ) -> None:
    for block in response.content:  
        if block.type == "text":
            print("\nText content:")
            print(block.text)

# 1 Write uc1_first_call.py that creates a client with anthropic.Anthropic() (no key argument)
# and sends one user message: "In one sentence, what does an order tracking number do?"

client = anthropic.Anthropic()
response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "In one sentence, what does an order tracking number do?"}
    ],
)

# 2 Print the whole response as JSON with response.model_dump_json(indent=2).
print("*" * 10)
json_result = response.model_dump_json(indent=2)
print(json_result)

# 3 Label every top-level field in your notes: id, type, role, model, content, stop_reason,
# stop_sequence, usage.
print("\nTop-level fields:")
print(f"id: {response.id }")
print(f"type: {response.type}")
print(f"role: {response.role}")
print(f"model: {response.model}")
print(f"content: {response.content}")
print(f"stop_reason: {response.stop_reason}")
print(f"stop_sequence: {response.stop_sequence}")
print(f"usage: {response.usage}")
print("*" * 10)
# 4 Print only the text by looping over response.content and checking block.type == "text".
print_content(response)

# 5 Run it again with max_tokens=10. Record the new stop_reason.
response_short = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=10,
    messages=[
        {"role": "user", "content": "In one sentence, what does an order tracking number do?"}
    ],
)
print_content(response_short)
print(f"stop_reason: {response_short.stop_reason}")
print(f"stop_sequence: {response_short.stop_sequence}")
print("*" * 10)
# 6 Run it with stop_sequences=["."]. Record stop_reason and stop_sequence.
response_stop_sequence = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1024,
    stop_sequences=["lets"],
    messages=[
        {"role": "user", "content": "In one sentence, what does an order tracking number do?"}
    ],
)
print_content(response_stop_sequence)
print(f"stop_reason: {response_stop_sequence.stop_reason}")
print(f"stop_sequence: {response_stop_sequence.stop_sequence}")
print("*" * 10)


            