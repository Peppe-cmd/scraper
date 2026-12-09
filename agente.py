
import re

from camoufox.sync_api import Camoufox

from analyzer import extract_public_data
from exporter import save_report


def analyze_page(username):

    url = f"https://www.instagram.com/{username}/"

    with Camoufox(headless=False) as browser:

        page = browser.new_page()

        print("\nApertura profilo:", username)

        try:

            response = page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=60000
            )

            print("Pagina aperta:", page.url)

            if response:
                print("HTTP:", response.status)

            page.wait_for_timeout(3000)

            data = extract_public_data(
                page,
                username
            )

            print("\nDATI PUBBLICI TROVATI:")

            print(data)

            save_report(data)

            input(
                "\nPremi INVIO per chiudere..."
            )

        except Exception as error:

            print("Errore:", repr(error))


if __name__ == "__main__":

    username = input(
        "Username Instagram senza @: "
    ).strip().lstrip("@")

    if re.fullmatch(r"[A-Za-z0-9._]{1,30}", username):

        analyze_page(username)

    else:

        print("Username non valido")
