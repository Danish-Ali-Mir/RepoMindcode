
import os
from dotenv import load_dotenv

from backend.services.github_service import fetch_repository

load_dotenv()

token = os.getenv("GITHUB_TOKEN")

repository = fetch_repository(
    "https://github.com/Danish-Ali-Mir/Machine-Learning-Projects.git",
    token=token
)

print("Repository:", repository["name"])
print("Description:", repository["description"])
print("Branch:", repository["branch"])
print("Commit:", repository["commit_sha"])
print("Total files fetched:", len(repository["files"]))

print("\nFirst five files:")

for file in repository["files"][:5]:
    print(file["path"])
