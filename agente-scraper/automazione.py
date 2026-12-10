
from camoufox.sync_api import Camoufox


class AutomazioneWeb:

    def __init__(self, headless=False):
        self.headless = headless
        self.browser = None
        self.page = None
        self.camoufox = None

    def avvia(self):
        self.camoufox = Camoufox(headless=self.headless)
        self.browser = self.camoufox.__enter__()
        self.page = self.browser.new_page()

        print("[CAMOUFOX] Browser avviato")

    def apri_pagina(self, url):
        self.page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=30000
        )

        print(f"[CAMOUFOX] Pagina aperta: {url}")
        return self.page.title()

    def leggi_contenuto(self):
        return self.page.locator("body").inner_text()

    def estrai_link(self):
        return self.page.locator("a[href]").evaluate_all("""
            elementi => elementi.map(a => ({
                titolo: a.innerText.trim(),
                url: a.href
            })).filter(a => a.titolo && a.url)
        """)

    def scorri_pagina(self):
        self.page.evaluate(
            "window.scrollTo(0, document.body.scrollHeight)"
        )

    def chiudi(self):
        if self.camoufox:
            self.camoufox.__exit__(None, None, None)
            self.camoufox = None
            self.browser = None
            self.page = None

            print("[CAMOUFOX] Browser chiuso")
def vai_indietro(self):
    self.page.go_back()
    print("[CAMOUFOX] Tornato alla pagina precedente")