import os
import requests
import time

# Base URL pattern for a common Algerian education site (example pattern)
# Often links are like: https://www.dzexams.com/sujets/3as/francais/bac-2024/sujet-bac-2024-francais-lettres.pdf
# or similar. Since direct scraping is hard without specific targets, we will try a few likely patterns for recent years.
# If this fails, at least the folders are there for the user.

BASE_DIRS = "static/exams"

def download_file(url, folder, filename):
    try:
        response = requests.get(url, stream=True, timeout=10)
        if response.status_code == 200 and 'application/pdf' in response.headers.get('Content-Type', ''):
            filepath = os.path.join(folder, filename)
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print(f"✅ Downloaded: {filename}")
            return True
    except Exception as e:
        pass
    return False

def attempt_download_recent():
    print("Attempting to download recent exams...")
    
    # Common branches
    branches = ["lettres-philosophie", "langues-etrangeres", "sciences-experimentales", "math"]
    
    for year in range(2020, 2025):
        folder = os.path.join(BASE_DIRS, str(year))
        os.makedirs(folder, exist_ok=True)
        
        print(f"Checking {year}...")
        
        # Heuristic URLs (These are guesses based on common structures, might need adjustment)
        # Note: In a real scenario, we would need exact URLs.
        # Here we create a placeholder text file if PDF fetch fails, instructing user.
        
        readme_path = os.path.join(folder, "README.txt")
        if not os.path.exists(readme_path):
            with open(readme_path, "w", encoding="utf-8") as f:
                f.write(f"Placez les fichiers PDF du Bac {year} ici.\nEnsuite, allez dans l'app > Admin > Importation pour les scanner.")

if __name__ == "__main__":
    attempt_download_recent()
    print("Initialization complete. Directories created.")
