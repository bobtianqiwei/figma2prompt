# Figma2Prompt

A Python script that extracts detailed design information from Figma files and generates structured prompts for AI code generation tools.

## Features

- 🎨 **Complete Design Extraction**: Extracts colors, fonts, spacing, layout, and visual effects
- 📱 **Section-based Organization**: Automatically organizes design elements by sections
- 🤖 **AI-Ready Prompts**: Generates detailed prompts for vibe coding and other AI tools
- ⚡ **Time-saving**: Eliminates manual screenshot and copy-paste workflows

## Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Get your Figma credentials**:

   **Figma File ID**:
   - Open your Figma file in the browser
   - Copy the file ID from the URL: `https://www.figma.com/file/FILE_ID/...`
   - Example: `bobtianqiweifigma2prompt123456789`

   **Figma API Token**:
   - Go to Figma → Account Settings → Personal Access Tokens
   - Click "Create new token"
   - Give it a name and copy the generated token
   - Example: `figd_bobtianqiweifigma2prompt_abcdef1234567890`

3. **Create environment file**:
   ```bash
   # Create .env file
   touch .env
   
   # Add your configuration (edit the file with your actual values)
   echo "FIGMA_FILE_KEY=your-figma-file-id" >> .env
   echo "FIGMA_API_KEY=your-figma-api-token" >> .env
   ```

4. **Run the script**:
   ```bash
   python figma2prompt.py
   ```

5. **Copy section prompts** to your AI coding tool

## Typical Workflow

The recommended workflow for using this tool with AI coding assistants:

1. **Export Figma screenshots** and import them into your coding tool (like Cursor, GitHub Copilot, etc.)
2. **Run this script** to generate detailed section prompts
3. **Copy each section prompt** one by one into your coding tool
4. **Modify each section** using the precise design specifications provided
5. **Iterate** through all sections until the design is complete

This approach combines visual reference (screenshots) with precise technical specifications (prompts) for the most accurate implementation.

## Output

The script generates detailed prompts for each design section, including:
- Precise dimensions and positioning
- Color values (hex + RGBA)
- Typography specifications
- Layout properties
- Visual effects and shadows

## Requirements

- Python 3.6+
- `requests` library
- `python-dotenv` library

## Installation

```bash
pip install -r requirements.txt
```

## Usage Example

```bash
$ python figma2prompt.py

==== FIGMA TO PROMPT - SECTION BY SECTION ====
Found 15 sections in the design

=== HEADER SECTION ===
Modify this section precisely according to the following specifications:

Design specifications:
FRAME: Header
  Size: 1440.0x80.0px
  Layout: HORIZONTAL
  Background: #ffffff (rgba(255, 255, 255, 1.0))
  ...
```

## License

MIT
