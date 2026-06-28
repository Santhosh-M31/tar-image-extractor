# Tar Image Extractor

A simple desktop GUI tool to batch-extract images from hundreds of `.tar` files into organised folders — one folder per tar file, with all images placed directly inside (no subfolders).

## Features

- Browse and select a **source folder** containing any number of `.tar` files
- Browse and select a **destination folder** for the output
- Automatically creates a named subfolder for each tar file in the destination
- Extracts only image files: `.jpg`, `.jpeg`, `.webp`
- Flattens any nested directory structure inside the tar — images land directly in the folder, ready to view
- Handles filename collisions automatically (appends `_1`, `_2`, etc.)
- Live log panel shows per-file progress and a progress bar tracks overall completion
- Runs extraction in a background thread — UI stays responsive

## Requirements

- **Python 3.7 or higher**
- No third-party packages — uses Python's standard library only (`tkinter`, `tarfile`, `threading`, `os`)

## Installation

### 1. Install Python

Download and install Python from [python.org](https://www.python.org/downloads/).

> **Windows users:** During installation, check **"Add Python to PATH"**.

Verify the installation:

```bash
python --version
```

### 2. Clone the repository

```bash
git clone https://github.com/Santhosh-M31/tar-image-extractor.git
cd tar-image-extractor
```

### 3. (Optional) Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 4. Install dependencies

No third-party packages are required. You can confirm by running:

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
python main.py
```

## Usage

1. **Source Folder** — click **Browse** and select the folder that contains your `.tar` files.
2. **Destination Folder** — click **Browse** and select where you want the extracted images to go.
3. Click **Extract Images**.

For every `archive.tar` found in the source folder, the app will:

- Create `destination/archive/`
- Extract all `.jpg`, `.jpeg`, and `.webp` files from the tar directly into that folder

The log panel shows results for each tar file processed.

## Example

```
Source/
├── batch_001.tar   (contains nested folders with jpg images)
├── batch_002.tar
└── batch_003.tar

Destination/
├── batch_001/
│   ├── photo_a.jpg
│   └── photo_b.jpg
├── batch_002/
│   └── image_x.webp
└── batch_003/
    └── shot_1.jpeg
```

## License

MIT
