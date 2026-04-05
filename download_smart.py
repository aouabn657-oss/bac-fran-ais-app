import requests
import os

# Common Weebly IDs for ency-education (these change but often stay same for a site section)
# We will try a few known prefixes found in common education archives
BASE_WEEBLY = "https://www.ency-education.com/uploads/3/0/9/3/309326"

STREAMS = {
    "SE": "sciences", # often 's' or 'sciences'
    "M": "math",
    "LP": "lettres",
    "LE": "langues"
}

YEARS = range(2021, 2025)

def try_download(year, stream_code, folder):
    # Ency-education often uses patterns like: francais-lp-bac2021.pdf
    filenames = [
        f"francais-{stream_code.lower()}-bac{year}.pdf",
        f"francais-{stream_code.lower()}-bac-{year}.pdf",
        f"sujet-bac-{year}-francais-{stream_code.lower()}.pdf"
    ]
    
    for fname in filenames:
        url = f"{BASE_WEEBLY}/{fname}"
        try:
            print(f"Trying {url}...")
            r = requests.get(url, timeout=5)
            if r.status_code == 200 and "application/pdf" in r.headers.get("Content-Type", ""):
                print(f"✅ FOUND: {fname}")
                with open(os.path.join(folder, fname), "wb") as f:
                    f.write(r.content)
                return True
        except:
            pass
    return False

def main():
    print("Starting smart download...")
    base_dir = "static/exams"
    
    for year in YEARS:
        target_dir = os.path.join(base_dir, str(year))
        os.makedirs(target_dir, exist_ok=True)
        
        for code in ["lp", "le", "ge", "s", "m", "tm"]:
            if try_download(year, code, target_dir):
                print(f"Downloaded {code} for {year}")

if __name__ == "__main__":
    main()
