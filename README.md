# YT2XMind

A Python script to convert YouTube video IDs into an XMind mind map with embedded video information.

## Features

*   Fetches YouTube video titles and thumbnails.
*   Generates an XMind mind map with each video as an attached topic.
*   Embeds video URL and thumbnail directly into the XMind node.
*   Supports input from `input.json` or direct command-line input.
*   Easy configuration via a `.env` file.

## Setup

1.  **Clone the Repository:**
    ```bash
    git clone <repository-url>
    cd YT2XMind
    ```

2.  **Configure Your Environment:**
    The script uses a `.env` file to manage settings like the output path for your mind maps.
    
    *   Create a copy of the example environment file:
        ```bash
        cp .env.example .env
        ```
    *   Open the `.env` file and set the `YT2XMIND_GDRIVE_PATH` variable to your desired output directory (e.g., your Google Drive folder).
        ```
        YT2XMIND_GDRIVE_PATH="/path/to/your/google/drive"
        ```

3.  **Install Dependencies:**
    This project uses `uv` for dependency management. Ensure you have `uv` installed.
    ```bash
    uv pip sync
    ```

4.  **XMind Template:**
    Ensure you have an XMind template file named `template.xmind` in the `assets/` directory. This script will use this template as the base for the new mind map.

## Usage

### Providing Video IDs

You can provide YouTube video IDs in two ways:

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

If `input.json` is not found, the- script will prompt you to enter video IDs manually. You can enter them as a comma-separated list or a JSON array.

### Running the Script

```bash
python main.py
```

After running, the script will:

1.  Prompt you for the output filename (default: `videoattached_<timestamp>.xmind`).
2.  Save the generated XMind file to the path configured in your `.env` file.

## Configuration

The primary method for configuration is the `.env` file as described in the **Setup** section.

Alternatively, you can set the `YT2XMIND_GDRIVE_PATH` as an environment variable in your shell. The script will prioritize the `.env` file if it exists.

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

## Project Structure

```
.
├── .env
├── .env.example
├── .gitignore
├── .python-version
├── assets/
│   └── template.xmind
├── input.json
├── main.py
├── pyproject.toml
├── README.md
└── uv.lock
```

