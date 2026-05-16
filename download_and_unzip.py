import os
import zipfile
import requests
from datetime import datetime, timedelta

# ==================== CONFIGURATION ====================
# Trying an older date range to see if the server responds better
START_DATE_STR = "2025-01-01"
END_DATE_STR = "2025-01-05" 

EXTRACT_DIR = "./ais_csv_data"
# =======================================================

# Using the standard URL again, but with a Browser "Mask"
BASE_URL = "http://web.ais.dk/aisdata/"

# This makes the script look like a real person using Chrome
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
}

start_date = datetime.strptime(START_DATE_STR, "%Y-%m-%d")
end_date = datetime.strptime(END_DATE_STR, "%Y-%m-%d")
os.makedirs(EXTRACT_DIR, exist_ok=True)

current_date = start_date
while current_date <= end_date:
    date_str = current_date.strftime("%Y-%m-%d")
    filename = f"aisdk-{date_str}.zip"
    file_url = f"{BASE_URL}{filename}"
    zip_path = os.path.join(EXTRACT_DIR, filename)
    
    print(f"--- Trying Day: {date_str} ---")
    
    try:
        # We add the 'headers' part here to bypass bot-blockers
        with requests.get(file_url, headers=HEADERS, stream=True, timeout=20) as response:
            if response.status_code == 200:
                print(f"  [1/3] Downloading {filename}...", end="", flush=True)
                with open(zip_path, "wb") as f:
                    for chunk in response.iter_content(chunk_size=1024*1024): # 1MB chunks
                        f.write(chunk)
                print(" Done.")
                
                print(f"  [2/3] Unzipping...", end="", flush=True)
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(EXTRACT_DIR)
                print(" Done.")
                
                os.remove(zip_path)
                print(f"  [3/3] Cleaned up zip.")
                
            else:
                print(f"  [SKIP] Server returned error {response.status_code} for this date.")
                
    except Exception as e:
        print(f"  [ERROR] Connection failed: {e}")
            
    current_date += timedelta(days=1)

print("\n🎉 Process finished.")