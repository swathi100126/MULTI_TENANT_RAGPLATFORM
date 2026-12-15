from rag.llm_generator import generate_answer

question = "Can organisations upload their own documents?"

context = """
Each organisation can upload its own documents.
"""

answer = generate_answer(
    question=question,
    context=context
)

print("\nAI GENERATED ANSWER:")
print(answer)