from camoufox.sync_api import Camoufox

print("Avvio Camoufox...")

try:
    with Camoufox(headless=False) as browser:
        print("Browser avviato!")

        page = browser.new_page()
        page.goto("https://example.com")

        input("Premi INVIO per chiudere...")

except Exception as e:
    print("ERRORE:", repr(e))