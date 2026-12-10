from agente import AgenteWeb


def main():

    print("================================")
    print("       AGENTE WEB AI")
    print("================================")

    agente = AgenteWeb()

    richiesta = input("\nCosa vuoi che faccia l'agente? ")

    if not richiesta.strip():
        print("Inserisci una richiesta valida.")
        return

    print("\n[AGENTE] Avvio navigazione...")

    risultato = agente.esegui(richiesta)

    print("\n===== RISULTATO FINALE =====")
    print(risultato)


if __name__ == "__main__":
    main()