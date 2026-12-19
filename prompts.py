
def zero_shot_prompt(text):
    return f"""
Rewrite the following sentence in a polite and respectful tone.
Preserve its original meaning.
Return only the rewritten sentence.

Sentence: {text}
"""


def few_shot_prompt(text):
    return f"""
Rewrite the sentence politely while preserving its meaning.

Examples:

Input: You don't know anything.
Output: I think there are some points we can explore together.

Input: Stop wasting my time.
Output: I would appreciate it if we could focus on the main discussion.

Now rewrite:

Input: {text}
Output:
"""


def role_based_prompt(text):
    return f"""
You are a professional communication assistant.
Rewrite the following sentence in a friendly,
polite and respectful tone.
Do not change its original meaning.

Sentence: {text}

Return only the polite sentence.
"""


def structured_prompt(text):
    return f"""
Transform the following sentence using these instructions:

1. Identify disrespectful wording.
2. Preserve the original message and intention.
3. Replace harsh wording with respectful language.
4. Keep the sentence natural and clear.

Do not change disagreement into agreement.
Return only the final rewritten sentence.

Sentence: {text}
"""
