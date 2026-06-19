import os
import ftplib
import sys

def upload_dir(ftp, local_dir, remote_dir):
    print(f"Syncing folder: {local_dir} -> {remote_dir}")
    
    # Try to create remote directory if it doesn't exist
    try:
        ftp.mkd(remote_dir)
        print(f"Created remote folder: {remote_dir}")
    except Exception:
        pass # Already exists or couldn't create
        
    try:
        ftp.cwd(remote_dir)
    except Exception as e:
        print(f"Failed to enter remote directory {remote_dir}: {e}")
        return

    for item in os.listdir(local_dir):
        local_path = os.path.join(local_dir, item)
        if os.path.isfile(local_path):
            # Skip hidden files
            if item.startswith("."):
                continue
            # Upload file
            print(f"Uploading file: {item}")
            try:
                with open(local_path, "rb") as f:
                    ftp.storbinary(f"STOR {item}", f)
            except Exception as upload_err:
                print(f"Error uploading {item}: {upload_err}")
        elif os.path.isdir(local_path):
            # Skip hidden directories like .git
            if item.startswith("."):
                continue
            # Recursively upload subdirectory
            upload_dir(ftp, local_path, item)
            # Navigate back up to current folder
            ftp.cwd("..")

def main():
    server = os.environ.get("FTP_SERVER")
    username = os.environ.get("FTP_USERNAME")
    password = os.environ.get("FTP_PASSWORD")
    
    if not all([server, username, password]):
        print("Error: Missing FTP credentials in environment variables.")
        sys.exit(1)
        
    script_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(script_dir)
    local_images_dir = os.path.join(repo_root, "assets", "images")
    
    if not os.path.exists(local_images_dir):
        print(f"Error: Local images folder not found at {local_images_dir}")
        sys.exit(1)
        
    try:
        print(f"Connecting to FTP: {server}")
        # Try secure FTPS first
        try:
            print("Attempting Secure FTP over TLS (FTPS)...")
            ftp = ftplib.FTP_TLS(server)
            ftp.login(username, password)
            ftp.prot_p() # secure data channel
            print("Connected securely via FTPS.")
        except Exception as tls_err:
            print(f"FTPS connection failed ({tls_err}). Falling back to plain FTP...")
            ftp = ftplib.FTP(server)
            ftp.login(username, password)
            print("Connected via plain FTP.")
        
        # Navigate to public_html/assets/images
        ftp.cwd("public_html")
        upload_dir(ftp, local_images_dir, "assets/images")
        
        ftp.quit()
        print("FTP synchronization finished successfully!")
    except Exception as e:
        print("FTP connection or upload failed:", e)
        sys.exit(1)

if __name__ == "__main__":
    main()
