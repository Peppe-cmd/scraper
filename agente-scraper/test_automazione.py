
from automazione import AutomazioneWeb

web = AutomazioneWeb(headless=False)

try:
    web.avvia()

    titolo = web.apri_pagina("https://www.python.org/")

    print("\nTITOLO PAGINA:")
    print(titolo)

    print("\nPRIMI 10 LINK:")

    link = web.estrai_link()

    for elemento in link[:10]:
        print(elemento)

    web.scorri_pagina()

    print("\nTEST COMPLETATO!")

finally:
    web.chiudi()
