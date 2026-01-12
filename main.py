import uuid
import urllib.request
import urllib.parse
import json
import zipfile
import shutil
import os
import sys
from datetime import datetime
from dotenv import load_dotenv

# --- GLOBAL CONFIGURATION ---
load_dotenv()
ASSETS_DIR = "./assets"
TEMPLATE_FILE = os.path.join(ASSETS_DIR, "template.xmind")
DATA_SOURCE = "input.json"

# Google Drive / Cloud Paths
GDRIVE_BASE = os.environ.get("YT2XMIND_GDRIVE_PATH")

if GDRIVE_BASE:
    print(f"Using Google Drive path from environment variable: {GDRIVE_BASE}")
else:
    GDRIVE_BASE = "."
    print(f"YT2XMIND_GDRIVE_PATH environment variable not set. Using current directory: {os.getcwd()}")

# --- 1. Utilities ---
def generate_uuid():
    return str(uuid.uuid4())

def get_timestamp():
    """Returns current date and time (e.g., 20260113_0239)"""
    return datetime.now().strftime("%Y%m%d_%H%M")

# --- 2. YouTube Metadata ---
def get_youtube_title(video_id):
    video_url = f"https://www.youtube.com/watch?v={video_id}"
    params = {"format": "json", "url": video_url}
    query_string = urllib.parse.urlencode(params)
    oembed_url = f"https://www.youtube.com/oembed?{query_string}"
    
    try:
        with urllib.request.urlopen(oembed_url) as response:
            data = json.loads(response.read().decode())
            return data.get("title")
    except Exception:
        return f"Unknown Title ({video_id})"

# --- 3. Node Creation ---
def create_youtube_node(video_id):
    print(f"  > Fetching metadata for: {video_id}...") 
    title = get_youtube_title(video_id)
    video_url = f"https://www.youtube.com/watch?v={video_id}"
    thumbnail_url = f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"
    
    return {
        "id": generate_uuid(),
        "title": title,
        "titleUnedited": True,
        "image": { "src": thumbnail_url },
        "href": video_url,
        "extensions": [{
            "provider": "org.xmind.ui.webVideo",
            "content": {
                "url": video_url,
                "thumbnail": thumbnail_url,
                "embedUrl": f"https://www.youtube.com/embed/{video_id}?autoplay=1"
            }
        }]
    }

# --- 4. XMind Injection ---
def update_xmind_with_nodes(source_template, output_path, video_ids):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    shutil.copy2(source_template, output_path)
    
    new_nodes = [create_youtube_node(v_id) for v_id in video_ids]
    
    temp_zip = output_path + ".tmp"
    with zipfile.ZipFile(output_path, 'r') as zin:
        with zipfile.ZipFile(temp_zip, 'w') as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == 'content.json':
                    content = json.loads(data.decode('utf-8'))
                    root_topic = content[0]["rootTopic"]
                    if "children" not in root_topic:
                        root_topic["children"] = {"attached": []}
                    
                    root_topic["children"]["attached"].extend(new_nodes)
                    data = json.dumps(content, ensure_ascii=False).encode('utf-8')
                
                zout.writestr(item, data)
    
    os.replace(temp_zip, output_path)
    print(f"\n✅ Success! Mind map created: {output_path}")

# --- 5. Main Execution ---
if __name__ == "__main__":
    print(f"--- YT2XMind Generator ---")
    
    # Resolve Paths
    full_drive_path = os.path.expanduser(GDRIVE_BASE)
    current_time = get_timestamp()
    default_filename = f"videoattached_{current_time}.xmind"
    default_full_output = os.path.join(full_drive_path, default_filename)
    
    # Load IDs
    video_list = []
    if os.path.exists(DATA_SOURCE):
        print(f"📂 Reading from {DATA_SOURCE}...")
        try:
            with open(DATA_SOURCE, "r") as f:
                content = f.read().strip()
                if not content:  # Handle totally empty file
                    print(f"❌ Error: {DATA_SOURCE} is empty.")
                    sys.exit(1)
                video_list = json.loads(content)
        except json.JSONDecodeError:
            print(f"❌ Error: {DATA_SOURCE} contains invalid JSON.")
            sys.exit(1)
    else:
        user_input = input("input.json not found. Enter IDs manually: ").strip()
        if not user_input:
            print("❌ Error: No input provided. Terminating.")
            sys.exit(1)
        video_list = json.loads(user_input) if user_input.startswith("[") else user_input.split(",")

    # Termination check for empty array/list
    if not video_list:
        print("❌ Error: Video ID list is empty. Nothing to process. Terminating.")
        sys.exit(1)

    # Handle Output Path
    print(f"\nDefault Google Drive path: {full_drive_path}")
    user_path = input(f"Enter filename (Press Enter for '{default_filename}'): ").strip()
    
    output_file = default_full_output if not user_path else (
        os.path.expanduser(user_path) if ("/" in user_path or "\\" in user_path) 
        else os.path.join(full_drive_path, user_path)
    )

    if not output_file.lower().endswith(".xmind"):
        output_file += ".xmind"
    
    # Final Template Check
    if os.path.exists(TEMPLATE_FILE):
        update_xmind_with_nodes(TEMPLATE_FILE, output_file, video_list)
    else:
        print(f"❌ Error: Template file not found at {TEMPLATE_FILE}")
        sys.exit(1)