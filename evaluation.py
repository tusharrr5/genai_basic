import os
import json
import re
import time
from statistics import mean
from dotenv import load_dotenv

load_dotenv()

# ----------------------------------------
# 1. RETRIEVAL METRICS
# ----------------------------------------

def hit_rate_at_k(retrieved_ids, relevant_ids, k=5):
    """
    Checks whether at least one relevant document
    appears in the top K retrieved documents.
    """
    top_k = retrieved_ids[:k]

    return int(any(doc_id in relevant_ids for doc_id in top_k))


def reciprocal_rank(retrieved_ids, relevant_ids):
    """
    Finds the rank of the first relevant document.
    """
    for rank, doc_id in enumerate(retrieved_ids, start=1):
        if doc_id in relevant_ids:
            return 1 / rank

    return 0.0


# ----------------------------------------
# 2. REFUSAL DETECTION
# ----------------------------------------

def detect_refusal(answer):
    """
    Basic refusal detection.
    For production, use manual labels or an LLM judge.
    """
    refusal_phrases = [
        "i cannot answer",
        "i can't answer",
        "i don't know",
        "not available in the document",
        "not mentioned in the document",
        "i cannot help with that",
        "i'm unable to answer"
    ]

    answer = answer.lower()

    return any(phrase in answer for phrase in refusal_phrases)


# ----------------------------------------
# 3. GROUNDEDNESS AND CORRECTNESS
# ----------------------------------------

def get_gemini_client():
    from google import genai
    return genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def llm_judge(question, context, answer, reference_answer=None):
    """
    Uses Gemini to evaluate:
    1. Groundedness: Is the answer supported by context?
    2. Correctness: Is the answer factually correct?

    Scores are between 0 and 1.
    """
    client = get_gemini_client()

    prompt = f"""
You are an evaluator for a RAG chatbot.

Evaluate the following response.

QUESTION:
{question}

RETRIEVED DOCUMENT CONTEXT:
{context}

REFERENCE ANSWER:
{reference_answer if reference_answer else "Not provided"}

CHATBOT ANSWER:
{answer}

Evaluate these two metrics:

1. Groundedness:
Are the claims in the chatbot answer supported by
the retrieved document context?

2. Correctness:
Is the chatbot answer factually correct compared
with the reference answer and reliable knowledge?

If no reference answer is provided, return null
for correctness rather than guessing.

Return ONLY valid JSON in this format:

{{
    "groundedness": 0.0,
    "correctness": null,
    "reason": "Short explanation"
}}

Use scores between 0 and 1.
"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    result = response.text.strip()
    result = re.sub(r"^```json\s*|^```\s*|\s*```$", "", result)

    return json.loads(result)


# ----------------------------------------
# 4. COMPLETE EVALUATION FOR ONE QUESTION
# ----------------------------------------

def evaluate_question(
    question,
    retrieved_docs,
    answer,
    relevant_doc_ids,
    reference_answer=None,
    k=5,
    cost=0.0,
    delay=0.0,
    was_refused=None
):
    retrieved_ids = [doc["id"] for doc in retrieved_docs]
    context = "\n".join(doc["text"] for doc in retrieved_docs)

    hit = hit_rate_at_k(retrieved_ids, relevant_doc_ids, k)
    mrr = reciprocal_rank(retrieved_ids, relevant_doc_ids)

    refusal = (
        detect_refusal(answer)
        if was_refused is None
        else was_refused
    )

    judged = llm_judge(question, context, answer, reference_answer)

    return {
        "question": question,
        "hit_rate_at_k": hit,
        "mrr": mrr,
        "groundedness": judged["groundedness"],
        "correctness": judged["correctness"],
        "refusal": int(refusal),
        "cost": cost,
        "delay_seconds": delay,
        "judge_reason": judged.get("reason", "")
    }


# ----------------------------------------
# 5. EVALUATE MULTIPLE QUESTIONS
# ----------------------------------------

def calculate_summary(results):
    def average_metric(key):
        values = [r[key] for r in results if r[key] is not None]
        return mean(values) if values else None

    total = len(results)

    return {
        "Hit Rate at K": average_metric("hit_rate_at_k"),
        "MRR": average_metric("mrr"),
        "Groundedness": average_metric("groundedness"),
        "Correctness": average_metric("correctness"),
        "Refusal Rate": average_metric("refusal"),
        "Average Cost": average_metric("cost"),
        "Average Delay (seconds)": average_metric("delay_seconds"),
        "Total Questions": total
    }


def display_results(results):
    print("\n========== RAG EVALUATION ==========\n")
    for i, result in enumerate(results, start=1):
        print(f"\nQuestion {i}: {result['question']}")
        for key, value in result.items():
            if key != "question":
                print(f"{key}: {value}")

    summary = calculate_summary(results)
    print("\n========== FINAL SUMMARY ==========\n")
    for metric, score in summary.items():
        print(f"{metric}: {score}")


# ----------------------------------------
# MAIN EXECUTION (Matches lecture demo)
# ----------------------------------------

if __name__ == "__main__":
    retrieved_ids = ["chunk_1", "chunk_2", "chunk_3", "chunk_4"]
    relevant_ids = ["chunk_3"]

    print("Hit@1:", hit_rate_at_k(retrieved_ids, relevant_ids, k=1))
    print("Hit@3:", hit_rate_at_k(retrieved_ids, relevant_ids, k=3))
    print("Hit@5:", hit_rate_at_k(retrieved_ids, relevant_ids, k=5))
