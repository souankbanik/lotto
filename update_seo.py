import os
from datetime import datetime

def update_seo_tags():
    # Target path relative to repository root
    script_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(script_dir)
    html_path = os.path.join(repo_root, "in", "index.html")
    
    if not os.path.exists(html_path):
        print(f"Target index.html file not found at: {html_path}")
        return
        
    # Get today's live date (e.g., "17 June 2026")
    today_str = datetime.now().strftime("%d %B %Y")
    
    # Build target SEO replacement blocks matching the comments in HTML
    seo_start = "<!-- DYNAMIC_SEO:START (auto-generated daily by scripts/update_seo.py — do not edit by hand) -->"
    seo_end = "<!-- DYNAMIC_SEO:END -->"
    
    new_seo_content = f"""{seo_start}
<title>Lotto Globe - Dear Lottery Results Today {today_str} | 1 PM 6 PM 8 PM</title>
<meta name="description" content="Looking for dear lottery result today {today_str}? We upload daily Nagaland state dear lottery chart sambad result for 1 PM, 6 PM and 8 PM here." />
{seo_end}"""

    # Read the existing file content
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    # Splice the new date keywords directly into the header space
    if seo_start in content and seo_end in content:
        parts = content.split(seo_start)
        first_part = parts[0]
        second_part = parts[1].split(seo_end)[1]
        
        final_output = first_part + new_seo_content + second_part
        
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(final_output)
        print(f"SEO Meta tags successfully refreshed for target date: {today_str}")
    else:
        # Check fallback with normal hyphen if em-dash is not found
        seo_start_fallback = "<!-- DYNAMIC_SEO:START (auto-generated daily by scripts/update_seo.py - do not edit by hand) -->"
        if seo_start_fallback in content and seo_end in content:
            parts = content.split(seo_start_fallback)
            first_part = parts[0]
            second_part = parts[1].split(seo_end)[1]
            
            final_output = first_part + new_seo_content + second_part
            
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(final_output)
            print(f"SEO Meta tags successfully refreshed for target date: {today_str} (used hyphen fallback)")
        else:
            print("Error: Could not locate dynamic SEO anchor comments inside index.html.")

if __name__ == "__main__":
    update_seo_tags()
