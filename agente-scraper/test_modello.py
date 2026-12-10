from modello import ModelloAI

ai = ModelloAI()

risposta = ai.chiedi([
    {
        "role": "user",
        "content": "Presentati brevemente in italiano."
    }
])

print("\nRISPOSTA DEL MODELLO:")
print(risposta.content)
