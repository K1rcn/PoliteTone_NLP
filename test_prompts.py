
from prompts import (
    zero_shot_prompt,
    few_shot_prompt,
    role_based_prompt,
    structured_prompt
)

text = "Your opinion is useless."

prompts = {
    "Zero Shot": zero_shot_prompt,
    "Few Shot": few_shot_prompt,
    "Role Based": role_based_prompt,
    "Structured": structured_prompt
}

for name, function in prompts.items():
    print("\n", name)
    print(function(text))
    print("-" * 50)
