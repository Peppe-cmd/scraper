
from camoufox.sync_api import Camoufox


def open_public_page(url):

    with Camoufox(headless=False) as browser:

        page = browser.new_page()

        page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        print("Pagina aperta:", page.url)
        print("Titolo:", page.title())

        input("Premi INVIO per chiudere il browser...")
p

if __name__ == "__main__":

    url = input("Inserisci l'URL pubblico: ").strip()

    if url.startswith("https://www.instagram.com/"):
        open_public_page(url)
    else:
        print("Inserisci un URL pubblico Instagram valido.")
