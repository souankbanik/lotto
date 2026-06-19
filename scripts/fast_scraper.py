import urllib.request
import os
import time
import datetime
import ssl
import fitz  # PyMuPDF

# Bypass SSL certificate verification issues common in cPanel python environments
ssl._create_default_https_context = ssl._create_unverified_context

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def download_pdf(url, output_path):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
            content = response.read()
    except Exception as e:
        print(f"Failed to fetch {url}: {e}")
        return False
        
    if not content.startswith(b"%PDF"):
        print(f"Skipping {url}: Not a valid PDF.")
        return False
        
    with open(output_path, "wb") as f:
        f.write(content)
    print(f"Downloaded valid PDF from {url} to {output_path}")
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

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(script_dir)
    images_dir = os.path.join(repo_root, "assets", "images")
    os.makedirs(images_dir, exist_ok=True)
    
    # Calculate current date in IST
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    now_ist = now_utc + datetime.timedelta(hours=5, minutes=30)
    date_str = now_ist.strftime("%d-%m-%Y")
    
    print(f"Scraping for Date (IST): {date_str}")
    
    # Pre-fetch all available results for today to catch any other slots
    print("Pre-fetching all available results for today...")
    draws = {
        "1pm": f"https://lottery.sambad.com/pdf/lottery-sambad-1pm-{date_str}.pdf",
        "6pm": f"https://lottery.sambad.com/pdf/lottery-sambad-6pm-{date_str}.pdf",
        "8pm": f"https://lottery.sambad.com/pdf/lottery-sambad-8pm-{date_str}.pdf"
    }
    
    targets = {
        "1pm": "dear_result_1pm.png",
        "6pm": "dear_result_6pm.png",
        "8pm": "dear_result_8pm.png"
    }
    
    for key, url in draws.items():
        pdf_temp_path = os.path.join(script_dir, f"temp_{key}.pdf")
        png_dest_path = os.path.join(images_dir, targets[key])
        
        print(f"Checking {key} draw: {url}")
        if download_pdf(url, pdf_temp_path):
            try:
                convert_pdf_to_png(pdf_temp_path, png_dest_path)
            except Exception as conversion_error:
                print(f"Error converting {key} PDF: {conversion_error}")
            finally:
                if os.path.exists(pdf_temp_path):
                    os.remove(pdf_temp_path)
                    print(f"Cleaned up temp PDF: {pdf_temp_path}")
                    
    target_key = get_target_draw_key()
    if not target_key:
        print("Scraper ran outside of peak result hours. Finished.")
        return

    print(f"Starting look-ahead scraper loop targeting the {target_key} draw...")
    max_attempts = 20
    attempt = 1
    
    url = draws[target_key]
    pdf_temp_path = os.path.join(script_dir, f"temp_{target_key}.pdf")
    png_dest_path = os.path.join(images_dir, targets[target_key])
    
    while attempt <= max_attempts:
        print(f"\n--- Attempt {attempt} of {max_attempts} ---")
        if download_pdf(url, pdf_temp_path):
            try:
                convert_pdf_to_png(pdf_temp_path, png_dest_path)
                print(f"Successfully scraped and updated the {target_key} results!")
                break
            except Exception as conversion_error:
                print(f"Error converting {target_key} PDF: {conversion_error}")
            finally:
                if os.path.exists(pdf_temp_path):
                    os.remove(pdf_temp_path)
                    print(f"Cleaned up temp PDF: {pdf_temp_path}")
        
        if attempt < max_attempts:
            print("Official chart not found or not yet uploaded. Sleeping for 15 seconds before retrying...")
            time.sleep(15)
        attempt += 1
            
    if attempt > max_attempts:
        print(f"\nExceeded max attempts ({max_attempts}). The {target_key} draw sheet is not yet uploaded.")

if __name__ == "__main__":
    main()
