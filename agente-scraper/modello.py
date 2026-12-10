import ollama

class ModelloAI:

    def __init__(self, nome_modello="qwen2.5:7b"):
        self.nome_modello = nome_modello
        print(f"[AI] Modello caricato: {self.nome_modello}")

    def chiedi(self, messaggi, strumenti=None):
        risposta = ollama.chat(
            model=self.nome_modello,
            messages=messaggi,
            tools=strumenti or [],
            options={"temperature": 0.2}
        )
        return risposta.message
