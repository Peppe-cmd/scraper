import os
from bs4 import BeautifulSoup
import httpx
from pydantic import BaseModel, Field
import ollama
from urllib.parse import urljoin


# --- FASE 1: DEFINIZIONE DELLO SCHEMA DATI ---
# Usiamo Pydantic per creare un "contratto" rigoroso.
# L'AI sarà obbligata a rispondere rispettando esattamente questi campi.
class ElementoEstratto(BaseModel):
    titolo: str = Field(description="Il titolo o nome principale dell'elemento trovato")
    valore_o_sintesi: str | None = Field(
        default=None,
        description="Eventuale prezzo, data, numero o breve descrizione associata",
    )
    link_associato: str | None = Field(
        default=None,
        description="URL associato all'elemento, se presente nel testo",
    )


class RisultatoEstrazione(BaseModel):
    sommario_pagina: str = Field(description="Riassunto in massimo due frasi del contenuto della pagina")
    elementi: list[ElementoEstratto] = Field(description="Lista degli elementi estratti in base all'obiettivo")


# --- FASE 2: RACCOLTA E PULIZIA LOCALE (PRE-PROCESSING) ---


def scarica_e_pulisci(url: str, max_caratteri: int = 15000):
    """Scarica la pagina ed estrae testo e link."""

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; StudioScraperBot/1.0)"
    }

    with httpx.Client(follow_redirects=True, timeout=15.0) as client:
        risposta = client.get(url, headers=headers)
        risposta.raise_for_status()

    soup = BeautifulSoup(risposta.text, "html.parser")

    # Estrae i collegamenti prima di pulire l'HTML
    collegamenti = []

    for a in soup.find_all("a", href=True):
        titolo_link = a.get_text(" ", strip=True)
        href = a["href"].strip()

        if titolo_link and not href.startswith(
            ("javascript:", "mailto:", "tel:")
        ):
            collegamenti.append({
                "titolo": titolo_link,
                "url": urljoin(url, href)
            })

    # Rimuove gli elementi non informativi
    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()

    righe_pulite = [
        riga.strip()
        for riga in soup.get_text("\n").splitlines()
        if riga.strip()
    ]

    testo_finale = "\n".join(righe_pulite)

    return testo_finale[:max_caratteri], collegamenti[:100]

    # Limita la lunghezza per evitare di superare la finestra di contesto o sprecare token
    return testo_finale[:max_caratteri]



# --- FASE 3: INFERENZA SEMANTICA TRAMITE OLLAMA ---
def esegui_estrazione(url: str, obiettivo: str) -> RisultatoEstrazione:

    print(f"[1/2] Scaricamento e pulizia di: {url}...")
    testo_pagina, collegamenti = scarica_e_pulisci(url)

   prompt = (
    f"Obiettivo dell'utente: {obiettivo}\n"
    f"URL analizzato: {url}\n\n"
    f"--- TESTO DELLA PAGINA ---\n"
    f"{testo_pagina}\n\n"
    f"--- LINK DISPONIBILI ---\n"
    f"{collegamenti}\n\n"
    "Utilizza i link disponibili per associare "
    "ogni elemento al suo URL corretto. "
    "Non inventare collegamenti."
)

    print("[2/2] Analisi semantica con Ollama in corso...")

    risposta = ollama.chat(
        model="qwen2.5:7b",
        messages=[
            {
                "role": "system",
                "content": (
                    "Sei un analista dati preciso. "
                    "Estrai solo le informazioni esplicitamente "
                    "presenti nel testo fornito. "
                    "Non inventare mai dati mancanti: usa null."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        format=RisultatoEstrazione.model_json_schema(),
        options={
            "temperature": 0.1
        }
    )

    # Converte la risposta JSON nell'oggetto Pydantic
    risultato = RisultatoEstrazione.model_validate_json(
        risposta.message.content
    )

    return risultato



# --- ESECUZIONE ---
if __name__ == "__main__":
    url_target = "https://news.ycombinator.com/"
    obiettivo_utente = "Estrai le prime 5 notizie in homepage con il relativo titolo."

    risultato = esegui_estrazione(url_target, obiettivo_utente)
    
    # Stampa il risultato formattato in JSON
    print("\n--- RISULTATO VALIDATO ---")
    print(risultato.model_dump_json(indent=2))
