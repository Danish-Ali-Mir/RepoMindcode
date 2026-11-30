
from backend.services.llm_service import answer_question


question = "Which function multiplies two numbers, and how does it work?"

print("\nRepoMindcode AI")
print("=" * 50)

print("Question:", question)

answer = answer_question(question)

print("\nGenerated Answer")
print("=" * 50)

print(answer)

print("\nTest completed!")
