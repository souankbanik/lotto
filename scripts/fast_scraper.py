import urllib.request
import re
import os
import time
import datetime
import ssl
import fitz  # PyMuPDF

# Bypass SSL certificate verification issues common in cPanel python environments
ssl._create_default_https_context = ssl._create_unverified_context

homepage_url = "https://www.lotterysambad.com"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def fetch_homepage():
    req = urllib.request.Request(homepage_url, headers=headers)
    with urllib.request.urlopen(req) as response:
        return response.read().decode("utf-8")

def download_pdf(filename, output_path):
    download_url = f"https://www.lotterysambad.com/fetchtoday.php?filename={filename}"
    req = urllib.request.Request(download_url, headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
            content = response.read()
    except Exception as e:
        print(f"Failed to fetch {filename} from server: {e}")
        return False
        
    if not content.startswith(b"%PDF"):
        msg = content.decode('utf-8', errors='ignore').strip()
        print(f"Skipping {filename}: Not a valid PDF (server returned: {msg})")
        return False
        
    with open(output_path, "wb") as f:
        f.write(content)
    print(f"Downloaded valid PDF {filename} to {output_path}")
    return True

def convert_pdf_to_png(pdf_path, png_path):
    print(f"Converting {pdf_path} to {png_path}...")
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)  # first page
    pix = page.get_pixmap(dpi=150)
    pix.save(png_path)
    print(f"Successfully saved PNG to {png_path}")
    doc.close()

def get_target_draw_key():
    # Calculate IST time (UTC+5:30)
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    now_ist = now_utc + datetime.timedelta(hours=5, minutes=30)
    current_hour = now_ist.hour
    current_minute = now_ist.minute
    
    print(f"Current IST Time: {now_ist.strftime('%Y-%m-%d %I:%M:%S %p')}")
    
    # 12:50 PM - 1:40 PM IST
    if (current_hour == 12 and current_minute >= 50) or (current_hour == 13 and current_minute <= 40):
        return "1pm"
    # 5:50 PM - 6:40 PM IST
    elif (current_hour == 17 and current_minute >= 50) or (current_hour == 18 and current_minute <= 40):
        return "6pm"
    # 7:50 PM - 8:40 PM IST
    elif (current_hour == 19 and current_minute >= 50) or (current_hour == 20 and current_minute <= 40):
        return "8pm"
        
    return None

def scrape_and_update(target_key, script_dir, images_dir):
    try:
        html = fetch_homepage()
        html_clean = re.sub(r'<!--.*?-->', '', html, flags=re.DOTALL)
        pdf_filenames = re.findall(r'id=["\']([A-Za-z0-9\._\-]+\.PDF)["\']', html_clean, re.IGNORECASE)
        
        # Map filenames to their draw times
        results = {"1pm": None, "6pm": None, "8pm": None}
        for name in pdf_filenames:
            name_upper = name.upper()
            if name_upper.startswith("MN"):
                results["1pm"] = name
            elif name_upper.startswith("DN") or name_upper.startswith("DD"):
                results["6pm"] = name
            elif name_upper.startswith("EN") or name_upper.startswith("ED"):
                results["8pm"] = name
        
        # If target draw filename is not listed on the homepage yet, it's not found
        filename = results.get(target_key)
        if not filename:
            print(f"Target result filename for {target_key} is not listed on homepage yet.")
            return False
            
        pdf_temp_path = os.path.join(script_dir, f"temp_{target_key}.pdf")
        png_dest_path = os.path.join(images_dir, f"dear_result_{target_key}.png")
        
        # Download and verify PDF
        success = download_pdf(filename, pdf_temp_path)
        if success:
            try:
                convert_pdf_to_png(pdf_temp_path, png_dest_path)
                return True
            except Exception as conversion_error:
                print(f"Error converting {filename} to image: {conversion_error}")
            finally:
                if os.path.exists(pdf_temp_path):
                    os.remove(pdf_temp_path)
                    print(f"Cleaned up temp PDF: {pdf_temp_path}")
        return False
    except Exception as e:
        print(f"Error in scraping attempt: {e}")
        return False

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(script_dir)
    images_dir = os.path.join(repo_root, "assets", "images")
    os.makedirs(images_dir, exist_ok=True)
    
    # Always fetch and update all available files once at the beginning of the run
    # to catch any late uploads from previous draw slots immediately.
    print("Pre-fetching all available results listed on official site...")
    try:
        html = fetch_homepage()
        html_clean = re.sub(r'<!--.*?-->', '', html, flags=re.DOTALL)
        pdf_filenames = re.findall(r'id=["\']([A-Za-z0-9\._\-]+\.PDF)["\']', html_clean, re.IGNORECASE)
        
        results = {"1pm": None, "6pm": None, "8pm": None}
        for name in pdf_filenames:
            name_upper = name.upper()
            if name_upper.startswith("MN"): results["1pm"] = name
            elif name_upper.startswith("DN") or name_upper.startswith("DD"): results["6pm"] = name
            elif name_upper.startswith("EN") or name_upper.startswith("ED"): results["8pm"] = name
            
        targets = {"1pm": "dear_result_1pm.png", "6pm": "dear_result_6pm.png", "8pm": "dear_result_8pm.png"}
        for key, filename in results.items():
            if filename:
                pdf_temp_path = os.path.join(script_dir, f"temp_{key}.pdf")
                png_dest_path = os.path.join(images_dir, targets[key])
                if download_pdf(filename, pdf_temp_path):
                    convert_pdf_to_png(pdf_temp_path, png_dest_path)
                    if os.path.exists(pdf_temp_path): os.remove(pdf_temp_path)
    except Exception as e:
        print("Pre-fetch failed:", e)
        
    target_key = get_target_draw_key()
    if not target_key:
        print("Scraper ran outside of peak result hours. Finished.")
        return

    print(f"Starting look-ahead scraper loop targeting the {target_key} draw...")
    max_attempts = 20
    attempt = 1
    
    while attempt <= max_attempts:
        print(f"\n--- Attempt {attempt} of {max_attempts} ---")
        success = scrape_and_update(target_key, script_dir, images_dir)
        if success:
            print(f"Successfully scraped and updated the {target_key} results!")
            break
        else:
            if attempt < max_attempts:
                print("Official chart not found or not yet uploaded. Sleeping for 15 seconds before retrying...")
                time.sleep(15)
            attempt += 1
            
    if attempt > max_attempts:
        print(f"\nExceeded max attempts ({max_attempts}). The {target_key} draw sheet is not yet uploaded.")

if __name__ == "__main__":
    main()
