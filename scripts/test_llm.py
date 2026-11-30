
from backend.services.llm_service import answer_question


question = "How does the crop prediction system work?"

selected_repository = "Danish-Ali-Mir/Machine-Learning-Projects"


print("\nRepoMindcode AI")
print("=" * 50)

print("Repository:", selected_repository)
print("Question:", question)

answer = answer_question(
    query=question,
    repository=selected_repository,
    n_results=5
)

print("\nGenerated Answer")
print("=" * 50)

print(answer)

print("\nTest completed!")
