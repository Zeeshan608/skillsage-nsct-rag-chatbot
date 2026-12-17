from src.vectorstore import load_index
from src.rag_chain import answer_question, SCORE_THRESHOLD

print("Loading SkillSage...")
index, chunks = load_index()
print(f"Ready. Score threshold = {SCORE_THRESHOLD}")
print("Type your question. Type 'exit' to quit.\n")

history = []

while True:
    question = input("You: ").strip()
    if not question:
        continue
    if question.lower() in ("exit", "quit"):
        print("Goodbye!")
        break

    result = answer_question(question, index, chunks, history)

    source = "NSCT Guide" if result["mode"] == "pdf" else "General Knowledge"
    print(f"\n[Source: {source} | Pages: {result['pages']} | Score: {result['score']:.3f}]")
    print(f"SkillSage: {result['answer']}\n")

    history.append({"role": "user", "content": question})
    history.append({"role": "assistant", "content": result["answer"]})