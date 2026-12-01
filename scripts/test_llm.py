
from backend.services.llm_service import answer_question


# Repository to analyze
selected_repository = "Danish-Ali-Mir/Machine-Learning-Projects"


# Complete workflow question
question = """
Explain the crop prediction system from model training to prediction.

Cover:
1. Dataset loading and feature selection.
2. Training and testing data split.
3. Random Forest model training and evaluation.
4. Saving the trained model.
5. Loading the model in the API.
6. Processing user input.
7. Calculating crop probabilities.
8. Returning the top three crop recommendations.

Explain how train_model.py and main.py work together.
Use only the retrieved code as evidence.
"""


print("\nRepoMindcode AI")
print("=" * 60)

print("Repository:", selected_repository)
print("\nQuestion:", question)

print("\nGenerating answer...")
print("=" * 60)

answer = answer_question(
    query=question,
    repository=selected_repository,
    n_results=5
)

print("\nGenerated Answer")
print("=" * 60)

print(answer)

print("\n" + "=" * 60)
print("Test completed!")
