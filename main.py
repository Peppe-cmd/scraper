
import os
import pandas as pd

from meta_ads import get_ads


def main():
    print("=" * 40)
    print("       INSTAGRAM ADS MONITOR")
    print("=" * 40)

    page_ids = input(
        "\nInserisci uno o più Page ID separati da virgola: "
    ).strip()

    if not page_ids:
        print("Devi inserire almeno un Page ID.")
        return

    ids = [item.strip() for item in page_ids.split(",")]

    try:
        print("\nRicerca delle inserzioni in corso...")

        ads = get_ads(ids)

        if not ads:
            print("Nessuna inserzione trovata.")
            return

        os.makedirs("results", exist_ok=True)

        df = pd.json_normalize(ads)

        df.to_csv(
            "results/pubblicita.csv",
            index=False,
            encoding="utf-8-sig"
        )

        df.to_excel(
            "results/pubblicita.xlsx",
            index=False
        )

        print(f"\nInserzioni trovate: {len(ads)}")
        print("File salvati nella cartella results.")

    except Exception as error:
        print("\nErrore:", error)


if __name__ == "__main__":
    main()
