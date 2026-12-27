# Autonomous Company Intel Agent

An autonomous web-scraping and extraction agent built with **Playwright**, **BeautifulSoup**, **Markdownify**, **Pydantic**, and the **Gemini API** (`gemini-3.5-flash-lite`) to extract structured JSON profiles for target domains.

## Target Domains
- `postman.com`
- `supabase.com`
- `vapi.ai`

## Setup
1. Install dependencies:
   ```bash
   pip install playwright beautifulsoup4 markdownify python-dotenv google-genai pydantic
   playwright install chromium
