
from preprocessing import preprocess_text

texts = [
    "You don't know anything!",
    "Tumhein kuch samajh nahi aata",
    "تمہیں کچھ سمجھ نہیں آتا"
]

for text in texts:
    cleaned, language = preprocess_text(text)

    print("Original:", text)
    print("Cleaned:", cleaned)
    print("Language:", language)
    print("-------------------")
