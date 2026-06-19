import urllib.request
import os
import ssl
import datetime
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
        print(f"Failed to fetch from {url}: {e}")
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
    pix = page.get_pixmap(dpi=150)  # 150 DPI is crisp and readable
    pix.save(png_path)
    print(f"Successfully saved PNG to {png_path}")
    doc.close()

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(script_dir)
    images_dir = os.path.join(repo_root, "assets", "images")
    os.makedirs(images_dir, exist_ok=True)
    
    # Calculate current date in IST (UTC+5:30)
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    now_ist = now_utc + datetime.timedelta(hours=5, minutes=30)
    date_str = now_ist.strftime("%d-%m-%Y")
    print(f"Scraping for Date (IST): {date_str}")
    
    # Target direct URLs on lottery.sambad.com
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

if __name__ == "__main__":
    main()
