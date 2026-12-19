
from model import generate_response
from prompts import zero_shot_prompt

text = "Your opinion is useless."

prompt = zero_shot_prompt(text)

result = generate_response(prompt)

print("Original:", text)
print("Polite Version:", result)
