import urllib.request
import re
import os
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
        # Server returned error message (e.g. File Not Uploaded)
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
    pix = page.get_pixmap(dpi=150)  # 150 DPI is crisp and readable
    pix.save(png_path)
    print(f"Successfully saved PNG to {png_path}")
    doc.close()

def main():
    # Set up paths relative to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(script_dir)
    images_dir = os.path.join(repo_root, "assets", "images")
    
    # Ensure images directory exists
    os.makedirs(images_dir, exist_ok=True)
    
    try:
        html = fetch_homepage()
        print("Homepage fetched successfully.")
        
        # Clean HTML comments to avoid matching commented-out elements
        html_clean = re.sub(r'<!--.*?-->', '', html, flags=re.DOTALL)
        
        # Extract PDF filenames from element IDs
        pdf_filenames = re.findall(r'id=["\']([A-Za-z0-9\._\-]+\.PDF)["\']', html_clean, re.IGNORECASE)
        print("Found active PDF filenames on homepage:", pdf_filenames)
        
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
                
        print("Draw mappings:")
        for time_key, filename in results.items():
            print(f"  {time_key}: {filename}")
            
        # Target files config
        targets = {
            "1pm": "dear_result_1pm.png",
            "6pm": "dear_result_6pm.png",
            "8pm": "dear_result_8pm.png"
        }
        
        for key, filename in results.items():
            if not filename:
                print(f"No result filename listed on homepage for {key}. Skipping.")
                continue
                
            pdf_temp_path = os.path.join(script_dir, f"temp_{key}.pdf")
            png_dest_path = os.path.join(images_dir, targets[key])
            
            # Download and verify PDF
            success = download_pdf(filename, pdf_temp_path)
            if success:
                try:
                    # Convert to PNG
                    convert_pdf_to_png(pdf_temp_path, png_dest_path)
                except Exception as conversion_error:
                    print(f"Error converting {filename} to image: {conversion_error}")
                finally:
                    # Clean up temporary PDF
                    if os.path.exists(pdf_temp_path):
                        os.remove(pdf_temp_path)
                        print(f"Cleaned up temp PDF: {pdf_temp_path}")
            
    except Exception as e:
        print("Execution failed:", e)

if __name__ == "__main__":
    main()
