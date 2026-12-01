import sys
import time

sys.path.insert(0, "src")
from answer import answer

TEST_CASES = [
    ("How much does the jacket cost?", "149"),
    ("Is shipping free on a $120 order?", "free"),
    ("How long does standard delivery take?", "3 to 5"),
    ("What is the return policy?", "30 days"),
    ("How long do refunds take?", "7 business days"),
    ("Can I return a worn jacket?", "unworn"),
    ("Do returns need the tags attached?", "tags"),
    ("What material is the jacket made of?", "organic cotton"),
    ("What is the lining made of?", "recycled polyester"),
    ("What are the buttons made of?", "recycled metal"),
    ("What sizes are available?", "XS to XXL"),
    ("Does the jacket run large or small?", "one size large"),
    ("What size should I pick if I'm between sizes?", "smaller"),
    ("How should I wash the jacket?", "cold"),
    ("Can I tumble dry it?", "low"),
    ("Can I bleach it?", "do not bleach"),
    ("When does the jacket launch?", "March 3, 2027"),
    ("Who is the target customer?", "urban professionals"),
    ("What age group is it for?", "25 to 40"),
    ("What makes this jacket different?", "size-fit profile"),
    ("Has the recycled-content certification been confirmed?", "not confirmed"),
    ("Does the jacket come in blue?", "don't know"),
    ("What is the warranty?", "don't know"),
    ("Is there a men's version?", "don't know"),
    ("How much does the jacket weigh?", "don't know"),
]


def score(output, expected):
    return expected.lower() in output.lower()

def ask(question):
    for attempt in range(3):
        try:
            return answer(question)
        except Exception as error:
            message = str(error)
            if "per day" in message.lower():
                raise SystemExit("Daily Gemini free quota used up. Re-run after it resets.")
            print("   retrying after error:", message[:80])
            time.sleep(20)
    return "ERROR: no answer after 3 tries"

def run_evals():
    passed = 0
    for question, expected in TEST_CASES:
        output = ask(question)
        ok = score(output, expected)
        if ok:
            passed += 1
            print("PASS |", question)
        else:
            print("FAIL |", question)
            print("       expected:", expected)
            print("       got:", output)
        time.sleep(13) # Sleep to avoid rate limiting
    print(f"\n{passed} of {len(TEST_CASES)} passed")


if __name__ == "__main__":
    run_evals()