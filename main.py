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
import argparse

# --- GLOBAL CONFIGURATION ---
load_dotenv()
ASSETS_DIR = "./assets"
TEMPLATE_FILE = os.path.join(ASSETS_DIR, "template.xmind")
DATA_SOURCE = "input.json"

# Default output directory
DEFAULT_OUTPUT_DIR = os.environ.get("YT2XMIND_OUTPUT_PATH")

if DEFAULT_OUTPUT_DIR:
    print(f"Using default output directory from environment variable: {DEFAULT_OUTPUT_DIR}")
else:
    DEFAULT_OUTPUT_DIR = "."
    print(f"YT2XMIND_OUTPUT_PATH environment variable not set. Using current directory: {os.getcwd()}")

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
    # Ensure the output directory exists
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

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
def main():
    parser = argparse.ArgumentParser(description="Generate an XMind mind map from a list of YouTube video IDs.")
    parser.add_argument("-i", "--input", default=DATA_SOURCE, help=f"Path to the input JSON file. Defaults to '{DATA_SOURCE}'.")
    parser.add_argument("-o", "--output", help="Path to the output XMind file. Can be a full path or a filename. If not provided, you will be prompted.")
    args = parser.parse_args()

    print(f"--- YT2XMind Generator ---")

    # Load IDs from the specified input file or manual entry
    video_list = []
    input_source = args.input
    if os.path.exists(input_source):
        print(f"📂 Reading from {input_source}...")
        try:
            with open(input_source, "r") as f:
                content = f.read().strip()
                if not content:
                    print(f"❌ Error: {input_source} is empty.")
                    sys.exit(1)
                video_list = json.loads(content)
        except json.JSONDecodeError:
            print(f"❌ Error: {input_source} contains invalid JSON.")
            sys.exit(1)
    else:
        user_input = input(f"Input file '{input_source}' not found. Enter IDs manually (comma-separated or JSON array): ").strip()
        if not user_input:
            print("❌ Error: No input provided. Terminating.")
            sys.exit(1)
        try:
            if user_input.startswith("["):
                video_list = json.loads(user_input)
            else:
                video_list = [id.strip() for id in user_input.split(",")]
        except json.JSONDecodeError:
            print("❌ Error: Invalid JSON or comma-separated list provided.")
            sys.exit(1)
            
    if not video_list:
        print("❌ Error: Video ID list is empty. Nothing to process.")
        sys.exit(1)

    # Determine the final output path
    output_file = ""
    if args.output:
        # If --output is provided, use it directly
        output_file = os.path.expanduser(args.output)
    else:
        # Otherwise, enter interactive mode
        output_dir = os.path.expanduser(DEFAULT_OUTPUT_DIR)
        current_time = get_timestamp()
        default_filename = f"videoattached_{current_time}.xmind"
        
        print(f"\nDefault output directory: {output_dir}")
        user_path = input(f"Enter output filename (or a full path). Press Enter for '{default_filename}': ").strip()
        
        if user_path:
            # If user entered a path, check if it's absolute. If not, join with the default dir.
            if os.path.isabs(user_path) or user_path.startswith('./') or user_path.startswith('../'):
                output_file = os.path.expanduser(user_path)
            else:
                output_file = os.path.join(output_dir, user_path)
        else:
            # If user just pressed Enter, use the default filename in the default dir
            output_file = os.path.join(output_dir, default_filename)

    # Ensure the filename ends with .xmind
    if not output_file.lower().endswith(".xmind"):
        output_file += ".xmind"
    
    # Check for the template file and proceed
    if os.path.exists(TEMPLATE_FILE):
        update_xmind_with_nodes(TEMPLATE_FILE, output_file, video_list)
    else:
        print(f"❌ Error: Template file not found at {TEMPLATE_FILE}")
        sys.exit(1)

if __name__ == "__main__":
    main()