
import os
import requests
from dotenv import load_dotenv

load_dotenv(override=True)

token = os.getenv("GITHUB_TOKEN", "").strip()

print("Token loaded:", bool(token))
print("Token prefix:", token[:12] if token else "Missing")
print("Token length:", len(token))

response = requests.get(
    "https://api.github.com/user",
    headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json"
    },
    timeout=30
)

print("Status:", response.status_code)

if response.ok:
    print("GitHub authentication successful!")
    print("Username:", response.json()["login"])
else:
    print("Authentication failed:", response.text)
