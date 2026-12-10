
import ollama

risposta = ollama.chat(
    model="qwen2.5:7b",
    messages=[
        {
            "role": "user",
            "content": "Ciao! Presentati brevemente in italiano."
        }
    ]
)

print(risposta["message"]["content"])
