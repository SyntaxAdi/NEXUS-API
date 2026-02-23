"""
Interactive client for Nexus Gateway API.
"""

import json
import requests

BASE_URLS = [
    "https://aadityapawarx1-nexus-api-1.hf.space",
    "https://aadityapawarx1-nexus-api-2.hf.space",
    "https://aadityapawarx1-nexus-api-3.hf.space",
    "https://aadityapawarx1-nexus-api-4.hf.space",
    "https://aadityapawarx1-nexus-api-5.hf.space",
    "https://aadityapawarx1-nexus-api-6.hf.space"
]
API_KEY = input("Enter API key: ").strip()


def check_status():
    for url in BASE_URLS:
        print(f"\n[{url}]")
        try:
            r = requests.get(f"{url}/status", headers={"X-API-Key": API_KEY})
            if r.status_code == 200:
                data = r.json()
                print(f"  State       : {data['state']}")
                print(f"  Current     : {data['current_file']}")
                print(f"  Completed   : {len(data['completed'])}/{data['total']}")
                print(f"  Failed      : {data['failed']}")
            else:
                print(f"  Error: {r.status_code} — {r.text}")
        except Exception as e:
            print(f"  Request failed: {e}")


def search():
    query = input("Search: ").strip()
    if not query:
        print("  Empty query.")
        return

    count = 0
    print("  Searching... (streaming results)")
    
    for url in BASE_URLS:
        print(f"\n  --- Querying {url} ---")
        try:
            # Use stream=True to handle NDJSON
            with requests.get(
                f"{url}/search",
                headers={"X-API-Key": API_KEY},
                params={"search": query},
                stream=True,
                timeout=180
            ) as r:
                
                if r.status_code != 200:
                    print(f"  Error: {r.status_code} — {r.text}")
                    continue

                # Read line by line (Raw Text)
                for line in r.iter_lines():
                    if not line:
                        continue
                    
                    # Decode bytes to string
                    text = line.decode("utf-8", errors="replace")
                    
                    # Check for error JSON (only case we might see JSON is error)
                    if text.startswith('{"error":'):
                        try:
                            err = json.loads(text)
                            print(f"  [ERROR] {err['error']}")
                            continue
                        except:
                            pass

                    count += 1
                    # Format: filename:content (ripgrep default)
                    print(f"  [{count}] {text}")

        except Exception as e:
            print(f"  Request failed: {e}")

    if count == 0:
        print("\n  No matches found globally.")
    else:
        print(f"\n  Total results globally: {count}")


def main():
    while True:
        print("\n┌─────────────────────┐")
        print("│  1. Check Status    │")
        print("│  2. Search          │")
        print("│  3. Exit            │")
        print("└─────────────────────┘")

        choice = input("Select: ").strip()

        if choice == "1":
            check_status()
        elif choice == "2":
            search()
        elif choice == "3":
            print("Bye.")
            break
        else:
            print("  Invalid option.")


if __name__ == "__main__":
    main()
