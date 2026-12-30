from rag.llm import generate_answer

question = "What is Agency Pro onboarding?"

context = """
Source: sample.pdf
Page: 1

Agency Pro onboarding includes five phases:
Application, Verification, Designated Person,
Contracting, and Activation.
"""

answer = generate_answer(question, context)

print("\nGemini Response:\n")
print(answer)