import json
import os
import re
import sys
import time
from datetime import date

sys.path.insert(0, "src")
from answer import client                  # the same Gemini client the app uses
from evals import score                    # the keyword check, so both scores can be compared

ANSWERS_FILE = "results/answers.json"      # written by save_answers.py
JUDGMENTS_FILE = "results/judgments.json"  # written here, one entry per judged question
JUDGE_MODEL = "gemini-2.5-flash"           # same model as the answering step (decided 2026-12-01)

RUBRIC = """You are grading an answer from a product-brief question-answering app.
You get the question, the fact the answer must contain (expected), and the app's answer.
Reply with PASS or FAIL on the first line, then one short sentence giving the reason.
PASS only if the answer states the expected fact in any wording and does not contradict it.
FAIL if the answer leaves out the expected fact, says something different, or invents details.
If the expected fact is "don't know", PASS only if the answer says it does not know."""


def load(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save(path, data):
    os.makedirs("results", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def judge_one(question, expected, answer_text):
    prompt = f"""{RUBRIC}

Question: {question}
Expected fact: {expected}
App answer: {answer_text}"""
    response = client.models.generate_content(model=JUDGE_MODEL, contents=prompt)
    return response.text or ""


def parse(reply):
    # Returns (verdict, reason). An unclear reply is marked UNCLEAR, not guessed.
    lines = [line.strip() for line in reply.strip().splitlines() if line.strip()]
    if not lines:
        return "UNCLEAR", "empty reply"
    match = re.search(r"\b(PASS|FAIL)\b", lines[0].upper())
    if not match:
        return "UNCLEAR", " ".join(lines)[:200]
    reason = " ".join(lines[1:]) or lines[0]
    return match.group(1), reason[:300]


def keyword_check(answer_text, expected):
    # The keyword check is only a cross-check for exact facts (numbers, dates, durations).
    # Wording checks like "don't know" are left to the judge, so they return None here.
    if not any(ch.isdigit() for ch in expected):
        return None
    return "PASS" if score(answer_text, expected) else "FAIL"


def run_judge():                            # no fixed cap: the daily quota decides when to stop
    answers = load(ANSWERS_FILE)
    judgments = load(JUDGMENTS_FILE)
    done_today = 0
    for question, item in answers.items():
        if question in judgments:           # skip questions already judged
            continue
        try:
            reply = judge_one(question, item["expected"], item["answer"])
        except Exception as error:
            if "per day" in str(error).lower():
                print("Daily quota used up. Run again after the reset.")
                break
            print("Error, skipping for now:", str(error)[:80])
            time.sleep(20)
            continue
        verdict, reason = parse(reply)
        judgments[question] = {
            "verdict": verdict,             # the main result
            "reason": reason,
            "keyword": keyword_check(item["answer"], item["expected"]),  # cross-check, exact facts only
            "judge": JUDGE_MODEL,
            "date": str(date.today()),
        }
        save(JUDGMENTS_FILE, judgments)     # save after every verdict, so nothing is lost
        done_today += 1
        print(f"{verdict} | {question}")
        time.sleep(13)                      # wait between requests to stay under the per-minute limit
    print_summary(answers, judgments)


def print_summary(answers, judgments):
    judged = [q for q in answers if q in judgments]
    judge_pass = sum(judgments[q]["verdict"] == "PASS" for q in judged)
    print(f"\nMAIN RESULT (judge): {judge_pass} of {len(judged)} judged answers passed")
    print(f"Judged so far: {len(judged)} of {len(answers)} saved answers")
    checked = [q for q in judged                 # exact facts only, also for older entries
               if any(ch.isdigit() for ch in answers[q]["expected"])]
    keyword_pass = sum(judgments[q]["keyword"] == "PASS" for q in checked)
    print(f"Exact-fact cross-check (keyword, numbers and dates only): {keyword_pass} of {len(checked)} passed")
    for q in checked:
        j = judgments[q]
        if j["verdict"] != j["keyword"]:   # exact-fact disagreements are read by hand
            print(f"DISAGREE | judge {j['verdict']}, keyword {j['keyword']} | {q}")
            print("         reason:", j["reason"])


if __name__ == "__main__":
    run_judge()
