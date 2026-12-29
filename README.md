# 🐶 PaperHound

PaperHound is a lightweight Python tool that queries the Crossref API for recent biomedical and machine learning research papers, filters out review articles, and organizes matching studies by topic. I built it to automate weekly literature tracking via email while offering an easy desktop launcher to share results with colleagues.

## Folder Structure
- `weekly_digest.py` — Headless script designed for scheduled weekly email digests via Gmail SMTP
- `PaperHoundApp.py` — Minimal Tkinter desktop application that fetches recent papers and opens a styled HTML report in your browser
- `requirements.txt` — Required third-party Python dependencies

## Requirements
- Python 3.10+
- Required packages: `requests`, `beautifulsoup4` (`tkinter` is included with standard Python installations)

## Quick Start
1. Clone or download this repository:
   ```bash
   git clone [https://github.com/yourusername/paperhound.git](https://github.com/yourusername/paperhound.git)
   cd paperhound
