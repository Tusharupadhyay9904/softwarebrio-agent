# Autonomous Company Intel Agent

Autonomous web-scraping and extraction agent built with **Playwright**, **BeautifulSoup**, **Markdownify**, **Pydantic**, and the **Gemini API** (`gemini-3.5-flash-lite`) to extract structured JSON profiles for target domains.

## Target Domains
- `postman.com`
- `supabase.com`
- `vapi.ai`

## Setup
1. Install dependencies:
   `pip install playwright beautifulsoup4 markdownify python-dotenv google-genai pydantic`
   `playwright install chromium`
2. Create a local `.env` file in the project root (do not commit or zip `.env`):
   `GEMINI_API_KEY=your_gemini_api_key_here`

## Usage
`python main.py`

## Output
Generates `output.json` containing `domain`, `company_overview`, `target_audience`, `contact_points`, `leadership`, `confidence_score`, and `status`.
