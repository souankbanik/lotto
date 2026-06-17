import os
import shutil

def main():
    # Set up paths relative to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(script_dir)
    images_dir = os.path.join(repo_root, "assets", "images")
    archive_dir = os.path.join(images_dir, "archive")
    
    # Ensure archive directory exists
    os.makedirs(archive_dir, exist_ok=True)
    
    # Files mapping
    rotation = {
        "dear_result_1pm.png": "result_1pm_yesterday.png",
        "dear_result_6pm.png": "result_6pm_yesterday.png",
        "dear_result_8pm.png": "result_8pm_yesterday.png"
    }
    
    print("Starting daily lottery results rotation...")
    for today_file, yesterday_file in rotation.items():
        src_path = os.path.join(images_dir, today_file)
        dest_path = os.path.join(archive_dir, yesterday_file)
        
        if os.path.exists(src_path):
            try:
                # Copy today's file to the yesterday archive slot
                shutil.copy2(src_path, dest_path)
                print(f"Successfully rotated {today_file} -> archive/{yesterday_file}")
            except Exception as e:
                print(f"Error copying {today_file} to archive: {e}")
        else:
            print(f"Source file {today_file} does not exist. Skipping.")
            
    print("Rotation task completed.")

if __name__ == "__main__":
    main()
