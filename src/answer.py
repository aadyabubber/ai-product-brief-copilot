import os
from dotenv import load_dotenv
from google import genai
from index import search

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-2.5-flash"


def answer(question):
    hits = search(question)
    context = "\n\n".join(f"[page {h['page']}] {h['text']}" for h in hits)
    prompt = f"""Answer the question using only the text below.
If the answer is not in the text, say you don't know.
Answer in one complete sentence.

Text:
{context}

Question: {question}"""
    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text


if __name__ == "__main__":
    print(answer("Does the jacket come in blue?"))