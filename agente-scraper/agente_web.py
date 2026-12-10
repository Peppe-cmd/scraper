
import json
from urllib.parse import urljoin, urlparse

import httpx
import ollama
from bs4 import BeautifulSoup


# --- CONFIGURAZIONE ---

MODELLO = "qwen2.5:7b"
MAX_PASSAGGI = 12

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; StudioAgentBot/1.0)"
}


# --- STRUMENTO 1: LETTURA DEL CONTENUTO ---

def leggi_contenuto_pagina(url: str) -> str:
    """
    Scarica una pagina web e restituisce il testo pulito.
    """

    print(f"\n[TOOL ESEGUITO] Lettura testo da: {url}")

    try:
        if urlparse(url).scheme not in ("http", "https"):
            return "Errore: URL non valido."

        with httpx.Client(
            follow_redirects=True,
            timeout=15.0
        ) as client:

            resp = client.get(url, headers=HEADERS)
            resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup([
            "script", "style", "noscript",
            "svg", "nav", "footer", "header"
        ]):
            tag.decompose()

        righe = [
            r.strip()
            for r in soup.get_text("\n").splitlines()
            if r.strip()
        ]

        return "\n".join(righe)[:12000]

    except Exception as errore:
        return f"Errore durante il caricamento di {url}: {errore}"


# --- STRUMENTO 2: ESPLORAZIONE DEI LINK ---

def esplora_link_pagina(url: str) -> list[dict[str, str]]:
    """
    Estrae i primi 30 collegamenti ipertestuali
    presenti nella pagina.
    """

    print(f"\n[TOOL ESEGUITO] Estrazione link da: {url}")

    try:
        if urlparse(url).scheme not in ("http", "https"):
            return [{"errore": "URL non valido"}]

        with httpx.Client(
            follow_redirects=True,
            timeout=15.0
        ) as client:

            resp = client.get(url, headers=HEADERS)
            resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")

        link_trovati = []
        link_visitati = set()

        for a in soup.find_all("a", href=True):

            testo = a.get_text(strip=True)

            url_assoluto = urljoin(url, a["href"])
            url_assoluto = url_assoluto.split("#")[0]

            if (
                testo
                and urlparse(url_assoluto).scheme in ("http", "https")
                and url_assoluto not in link_visitati
            ):

                link_trovati.append({
                    "testo": testo[:80],
                    "url": url_assoluto
                })

                link_visitati.add(url_assoluto)

            if len(link_trovati) >= 30:
                break

        return link_trovati

    except Exception as errore:
        return [{"errore": str(errore)}]


# --- DEFINIZIONE DEI TOOLS PER OLLAMA ---

tools = [
    {
        "type": "function",
        "function": {
            "name": "leggi_contenuto_pagina",
            "description": (
                "Legge il contenuto testuale di una pagina web "
                "dato il suo URL. Usa questo strumento per "
                "analizzare una pagina."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "URL completo della pagina da leggere"
                    }
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "esplora_link_pagina",
            "description": (
                "Estrae i primi 30 link di una pagina web, "
                "restituendo il testo e l'URL assoluto. "
                "Usa questo strumento per navigare verso altre pagine."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "URL completo della pagina da esplorare"
                    }
                },
                "required": ["url"]
            }
        }
    }
]


# --- ASSOCIAZIONE TRA NOMI E FUNZIONI PYTHON ---

funzioni_disponibili = {
    "leggi_contenuto_pagina": leggi_contenuto_pagina,
    "esplora_link_pagina": esplora_link_pagina
}


# --- AVVIO DELL'AGENTE AUTONOMO ---

def avvia_agente(missione: str):

    print("\n===================================")
    print("       AGENTE WEB CON OLLAMA")
    print("===================================\n")

    print(f"Missione assegnata:\n{missione}\n")
    print("Avvio ragionamento e navigazione...\n")

    messaggi = [
        {
            "role": "system",
            "content": (
                "Sei un agente autonomo di ricerca web. "
                "Devi completare la missione assegnata utilizzando "
                "gli strumenti disponibili.\n\n"

                "ISTRUZIONI:\n"
                "1. Analizza l'URL iniziale fornito dall'utente.\n"
                "2. Usa esplora_link_pagina per individuare "
                "le pagine pertinenti.\n"
                "3. Usa leggi_contenuto_pagina per leggere "
                "le pagine selezionate.\n"
                "4. Puoi utilizzare gli strumenti più volte.\n"
                "5. Non inventare informazioni.\n"
                "6. Visita soltanto pagine pertinenti alla missione.\n"
                "7. Quando hai raccolto informazioni sufficienti, "
                "ferma la navigazione.\n"
                "8. Produci un rapporto finale chiaro, organizzato "
                "e basato sulle informazioni raccolte."
            )
        },
        {
            "role": "user",
            "content": missione
        }
    ]

    # Ciclo di ragionamento e utilizzo degli strumenti

    for passaggio in range(MAX_PASSAGGI):

        print(f"\n--- PASSAGGIO {passaggio + 1}/{MAX_PASSAGGI} ---")

        risposta = ollama.chat(
            model=MODELLO,
            messages=messaggi,
            tools=tools,
            options={
                "temperature": 0.2
            }
        )

        messaggi.append(risposta.message)

        # Se il modello non richiede altri strumenti,
        # significa che ha terminato il lavoro.

        if not risposta.message.tool_calls:

            print("\n--- RAPPORTO FINALE DELL'AGENTE ---")
            print(risposta.message.content)

            return risposta.message.content

        # Esecuzione degli strumenti richiesti dal modello

        for chiamata in risposta.message.tool_calls:

            nome_funzione = chiamata.function.name
            argomenti = chiamata.function.arguments

            print(f"\n[AGENTE] Richiesto strumento: {nome_funzione}")

            funzione = funzioni_disponibili.get(nome_funzione)

            if funzione is None:
                risultato_tool = "Errore: strumento non disponibile."

            else:
                try:
                    risultato_tool = funzione(**argomenti)

                except Exception as errore:
                    risultato_tool = f"Errore nell'esecuzione: {errore}"

            # Restituisce il risultato all'intelligenza artificiale

            messaggi.append({
                "role": "tool",
                "tool_name": nome_funzione,
                "content": (
                    risultato_tool
                    if isinstance(risultato_tool, str)
                    else json.dumps(
                        risultato_tool,
                        ensure_ascii=False
                    )
                )
            })

    print("\n[ATTENZIONE] Raggiunto il limite massimo di passaggi.")

    # Richiesta di un rapporto finale con i dati già raccolti

    messaggi.append({
        "role": "user",
        "content": (
            "Non utilizzare altri strumenti. "
            "Prepara ora il rapporto finale utilizzando "
            "soltanto le informazioni raccolte."
        )
    })

    risposta_finale = ollama.chat(
        model=MODELLO,
        messages=messaggi,
        options={"temperature": 0.2}
    )

    print("\n--- RAPPORTO FINALE DELL'AGENTE ---")
    print(risposta_finale.message.content)

    return risposta_finale.message.content


# --- ESECUZIONE ---

if __name__ == "__main__":

    missione_esempio = (
        "Parti da https://www.python.org/, esplora i link "
        "disponibili per trovare la sezione dedicata alla "
        "documentazione o alle guide per principianti, "
        "visitala e riassumi quali risorse vengono consigliate "
        "a chi inizia."
    )

    avvia_agente(missione_esempio)
import ollama