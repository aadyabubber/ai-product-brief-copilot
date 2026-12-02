import json
import os
import sys
import time
from datetime import date

sys.path.insert(0, "src")
from answer import answer
from evals import TEST_CASES

RESULTS_FILE = "results/answers.json"     # where the saved answers go

def load_saved():                          # read answers saved on earlier days
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_all(saved):                       # write everything saved so far
    os.makedirs("results", exist_ok=True)
    with open(RESULTS_FILE, "w", encoding="utf-8") as f:
        json.dump(saved, f, indent=2)

def run_batch(limit=20):                   # stay within the free daily allowance
    saved = load_saved()
    done_today = 0
    for question, expected in TEST_CASES:
        if question in saved:              # skip questions already answered
            continue
        if done_today >= limit:
            break
        try:
            reply = answer(question)
        except Exception as error:
            if "per day" in str(error).lower():
                print("Daily quota used up. Run again after the reset.")
                break
            print("Error, skipping for now:", str(error)[:80])
            time.sleep(20)
            continue
        saved[question] = {"expected": expected, "answer": reply, "date": str(date.today())}
        save_all(saved)                    # save after every answer, so nothing is lost
        done_today += 1
        print(f"saved {done_today}: {question}")
        time.sleep(13)                     # wait between requests to stay under the per-minute limit
    print(f"Saved answers so far: {len(saved)} of {len(TEST_CASES)}")

if __name__ == "__main__":
    run_batch()