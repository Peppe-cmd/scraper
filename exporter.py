
import os
import csv
import json


def save_report(data):

    os.makedirs("output", exist_ok=True)

    username = data["username"]

    # JSON
    json_path = f"output/{username}.json"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )

    # CSV
    csv_path = f"output/{username}.csv"

    with open(
        csv_path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.writer(f)

        writer.writerow(["Campo", "Valore"])

        for key, value in data.items():

            if isinstance(value, dict):
                value = json.dumps(
                    value,
                    ensure_ascii=False
                )

            writer.writerow([key, value])

    print("\nFile creati:")
    print(json_path)
    print(csv_path)
