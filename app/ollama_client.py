# We are using ChatOllama instead of ollama_client.py
# import os
# import requests
# 
# OLLAMA_HOST = os.getenv(
#     "OLLAMA_HOST",
#     "http://localhost:11434"
# )
# 
# def chat(prompt: str) -> str:
#     response = requests.post(
#         f"{OLLAMA_HOST}/api/chat",
#         json={
#             "model": "llama3.2",
#             "messages": [
#                 {
#                     "role": "user",
#                     "content": prompt
#                 }
#             ],
#             "stream": False
#         },
#         timeout=120
#     )
# 
#     response.raise_for_status()
# 
#     data = response.json()
# 
#     return data["message"]["content"]