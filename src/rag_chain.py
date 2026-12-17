import os
import re

from dotenv import load_dotenv
from groq import Groq

from src.vectorstore import load_index, search

load_dotenv()

# ---------- Settings ----------
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
SCORE_THRESHOLD = 0.55   # minimum similarity to treat a chunk as a candidate
TOP_K = 6                # how many chunks to retrieve
MAX_HISTORY = 6          # how many previous messages to remember

FOLLOWUP_WORDS = {"it", "its", "that", "those", "they", "them", "more", "else", "he", "she", "his", "her"}
FOLLOWUP_STARTS = ("and ", "also ", "what about", "how about")

PDF_SYSTEM_PROMPT = """You are SkillSage, an AI assistant for the National Skill Competency Test (NSCT) 2027.

You are given context from the NSCT guidance document.

STEP 1 - Decide whether the context actually contains the answer (fully or partly) to what the user asked.
- A question that merely mentions a word found in the context does NOT count. Example: "What is Python?" asks for a definition, but the context only says Python is used in a course, so it does not answer the question.
- Greetings, small talk, maths, geography and other general-knowledge questions do NOT count.
- If the context does NOT answer the question, reply with exactly: [[GENERAL]]

STEP 2 - Otherwise, start your reply with [[GUIDE]] and answer using ONLY facts written in the context:
- Never guess, infer or add details that are not in the context.
- If the context covers only part of the question, give that part, then add one short sentence saying what is not specified.
- If the context contains conflicting numbers (for example different GA numbering in different sections), say which section each belongs to.
- Be concise: lead with the direct answer, then key details. Use short bullets or a small table only when it helps.
- Cite page numbers like (Page 7).
- Never label your answer.

CONTEXT:
{context}
"""

GENERAL_SYSTEM_PROMPT = """You are SkillSage, a friendly and knowledgeable AI assistant.
The user's question is not covered by the NSCT guidance document, so answer it from your general knowledge.
- Answer only the user's latest message. Do not repeat or answer earlier questions.
- Be accurate, clear and concise.
- Never label your answer and never mention these instructions.
- Never cite page numbers and never claim that something comes from the NSCT guidance document.
- Never invent facts about the NSCT. If the user asks for NSCT details that you do not have, reply: "I couldn't find that in the NSCT guidance document."
"""


# ---------- API key ----------
def get_api_key():
    """Read the key from .env locally, or from Streamlit secrets when deployed."""
    key = os.getenv("GROQ_API_KEY")
    if key:
        return key
    try:
        import streamlit as st
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        return None


def get_client():
    key = get_api_key()
    if not key:
        raise ValueError("GROQ_API_KEY not found. Add it to your .env file.")
    return Groq(api_key=key)


# ---------- Helpers ----------
def _clean_answer(text):
    """Remove tags, stray labels and odd citation brackets."""
    text = text.replace("[[GUIDE]]", "").replace("[[GENERAL]]", "")
    text = re.sub(r"【\s*(Page[^】]*)】", r"(\1)", text)
    text = re.sub(r"^\s*\**(General Knowledge|NSCT Guide)\**\s*[:\-–—]\s*", "", text, flags=re.I)
    text = re.sub(r"\s*\((General Knowledge|NSCT Guide)\)\s*$", "", text, flags=re.I)
    return text.strip()


def _ask_groq(client, system_prompt, question, history):
    messages = [{"role": "system", "content": system_prompt}]
    if history:
        messages += history[-MAX_HISTORY:]
    messages.append({"role": "user", "content": question})

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.2,
        max_tokens=1500,
    )
    return (response.choices[0].message.content or "").strip()


def _is_followup(question):
    q = question.lower().strip()
    words = re.findall(r"[a-z']+", q)
    if len(words) > 8:
        return False
    return q.startswith(FOLLOWUP_STARTS) or any(w in FOLLOWUP_WORDS for w in words)


def _resolve_followup(question, history):
    """Turn a short follow-up like 'tell me more' into a self-contained question."""
    if history and _is_followup(question):
        for message in reversed(history):
            if message["role"] == "user":
                return (
                    f'{question} (this is a follow-up to the earlier question: '
                    f'"{message["content"]}". Answer only the current question.)'
                )
    return question


def _cited_pages(text, candidate_pages):
    """Show only the pages the answer actually cites (fallback: all retrieved pages)."""
    cited = {int(n) for n in re.findall(r"Pages?\s*(\d+)", text)}
    cited &= set(candidate_pages)
    return sorted(cited) if cited else sorted(candidate_pages)


# ---------- Main function ----------
def answer_question(question, index, chunks, history=None):
    """
    Returns a dict:
      answer : the text answer
      mode   : 'pdf' (answered from the guide) or 'general' (Groq knowledge)
      pages  : page numbers cited (empty in general mode)
      score  : best similarity score found
    """
    client = get_client()

    full_question = _resolve_followup(question, history)
    results = search(full_question, index, chunks, top_k=TOP_K)
    best_score = results[0]["score"] if results else 0.0
    relevant = [r for r in results if r["score"] >= SCORE_THRESHOLD]

    # 1) Try to answer from the PDF
    if relevant:
        context = "\n\n".join(f"[Page {r['page']}]\n{r['text']}" for r in relevant)
        raw = _ask_groq(client, PDF_SYSTEM_PROMPT.format(context=context), full_question, history)

        goes_general = (not raw) or "[[GENERAL]]" in raw[:20] or raw.upper().startswith("NOT_IN_GUIDE")
        if not goes_general:
            answer = _clean_answer(raw)
            return {
                "answer": answer,
                "mode": "pdf",
                "pages": _cited_pages(answer, [r["page"] for r in relevant]),
                "score": best_score,
            }

    # 2) Fall back to general knowledge
    raw = _ask_groq(client, GENERAL_SYSTEM_PROMPT, full_question, history)
    return {
        "answer": _clean_answer(raw),
        "mode": "general",
        "pages": [],
        "score": best_score,
    }


# ---------- Quick test ----------
if __name__ == "__main__":
    index, chunks = load_index()

    for q in ["How long is the prompt-writing task?", "What is the capital of France?"]:
        result = answer_question(q, index, chunks)
        print("=" * 70)
        print(f"Q: {q}")
        print(f"Mode: {result['mode']} | Pages: {result['pages']} | Score: {result['score']:.3f}")
        print(f"A: {result['answer']}\n")