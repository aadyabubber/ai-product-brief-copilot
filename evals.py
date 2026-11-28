# Each test case is a question, plus a word we expect to see in the answer.
TEST_CASES = [
    {"question": "What is the price?", "expected": "149"},
    {"question": "What is the return window?", "expected": "30 days"},
    {"question": "What material is the jacket?", "expected": "organic cotton"},
]


def fake_app(question):
    # Stand-in for the real Copilot. It always gives the same answers.
    answers = {
        "What is the price?": "The price is $149.",
        "What is the return window?": "Returns are accepted within 30 days.",
        "What material is the jacket?": "It is made of recycled polyester.",
    }
    return answers.get(question, "")


def score(output, expected):
    # Return True if the expected word appears in the output, ignoring capitals.
    return expected.lower() in output.lower()


def run_evals():
    passed = 0
    for case in TEST_CASES:
        output = fake_app(case["question"])
        ok = score(output, case["expected"])
        if ok:
            passed += 1
        print("PASS" if ok else "FAIL", "|", case["question"], "->", output)
    print(passed, "of", len(TEST_CASES), "passed")


if __name__ == "__main__":
    run_evals()