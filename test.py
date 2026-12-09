

from camoufox.sync_api import Camoufox

with Camoufox(headless=False) as browser:
    page = browser.new_page()

    urls = [
        "https://www.google.com",
        "https://www.cloudflare.com",
        "https://www.nike.com"
    ]

    for url in urls:
        try:
            print("\nTEST:", url, flush=True)

            response = page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=45000
            )

            print("OK:", page.url)
            print("STATUS:", response.status if response else "N/A")

        except Exception as e:
            print("ERRORE:", e)

    input("Premi INVIO per chiudere")