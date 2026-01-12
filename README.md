# YT2XMind

A Python script to convert YouTube video IDs into an XMind mind map with embedded video information.

## Features

*   Fetches YouTube video titles and thumbnails.
*   Generates an XMind mind map with each video as an attached topic.
*   Embeds video URL and thumbnail directly into the XMind node.
*   Supports input from `input.json` or direct command-line input.

## Setup

1.  **Clone the repository (after it's created):**
    ```bash
    git clone <repository-url>
    cd YT2XMind
    ```

2.  **Install Dependencies:**
    This project uses `uv` for dependency management. Ensure you have `uv` installed.
    ```bash
    uv sync
    ```
    (Note: The project currently uses only standard Python libraries, so `uv sync` might not install anything new but is good practice).

3.  **XMind Template:**
    Ensure you have an XMind template file named `template.xmind` in the `assets/` directory. This script will use this template as the base for the new mind map.

## Usage

### Providing Video IDs

YouYou can provide YouTube video IDs in two ways:

#### 1. Using `input.json`

Create a file named `input.json` in the project root directory. This file should contain a JSON array of YouTube video IDs. Example:

```json
[
    "VIDEO_ID_1",
    "VIDEO_ID_2",
    "VIDEO_ID_3"
]
```

#### 2. Manual Input

If `input.json` is not found, the script will prompt you to enter video IDs manually. You can enter them as a comma-separated list or a JSON array.

### Running the Script

```bash
python main.py
```

After running, the script will:

1.  Prompt you for the output filename (default: `videoattached_<timestamp>.xmind`).
2.  Save the generated XMind file to your Google Drive path configured in `main.py` (see **Configuration** below).

## Configuration

**Google Drive Path (`YT2XMIND_GDRIVE_PATH`)**

The script now uses an environment variable `YT2XMIND_GDRIVE_PATH` to determine the output directory for the generated XMind files. If this environment variable is not set, the script will default to saving the files in the current working directory.

To set the environment variable (replace `/path/to/your/google/drive` with your actual Google Drive path):

**macOS/Linux:**
```bash
export YT2XMIND_GDRIVE_PATH="/path/to/your/google/drive"
```

**Windows (Command Prompt):**
```cmd
set YT2XMIND_GDRIVE_PATH="C:\path\to\your\google\drive"
```

**Windows (PowerShell):**
```powershell
$env:YT2XMIND_GDRIVE_PATH="C:\path\to\your\google\drive"
```

It is recommended to add this line to your shell's profile file (e.g., `.bashrc`, `.zshrc`, `config.fish`, or system environment variables) to make it persistent.

## Project Structure

```
.gitignore
.python-version
input.json
main.py
pyproject.toml
README.md
uv.lock
assets/
└── template.xmind
```

