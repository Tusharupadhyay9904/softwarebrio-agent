import json
import os
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from google import genai
from google.genai import types
from markdownify import markdownify as md
from playwright.sync_api import sync_playwright
from schemas import CompanyIntel

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

TARGET_DOMAINS = ["postman.com", "supabase.com", "vapi.ai"]
RELEVANT_PATHS = ("/about", "/company", "/team", "/contact", "/pricing")


def clean_html_to_markdown(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "svg", "noscript", "iframe", "nav", "footer"]):
        tag.decompose()
    text = md(str(soup), heading_style="ATX")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)[:12000]


def scrape_domain(domain: str) -> str:
    base_url = f"https://{domain}"
    collected_text = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_default_timeout(15000)

        try:
            page.goto(base_url, wait_until="domcontentloaded")
            html = page.content()
            collected_text.append(f"## Homepage ({base_url})\n" + clean_html_to_markdown(html))

            links = set()
            soup = BeautifulSoup(html, "html.parser")
            for a in soup.find_all("a", href=True):
                href = a["href"].lower()
                if any(path in href for path in RELEVANT_PATHS):
                    full_url = urljoin(base_url, a["href"])
                    if urlparse(full_url).netloc.endswith(domain):
                        links.add(full_url)

            for sub_url in list(links)[:2]:
                try:
                    page.goto(sub_url, wait_until="domcontentloaded")
                    collected_text.append(f"## Subpage ({sub_url})\n" + clean_html_to_markdown(page.content()))
                except Exception:
                    continue
        finally:
            browser.close()

    return "\n\n".join(collected_text)[:15000]


def extract_intel(domain: str, markdown_content: str) -> CompanyIntel:
    prompt = f"""
    Extract structured company intelligence for {domain} from the cleaned website markdown below.
    If an email or LinkedIn URL is not explicitly present, leave it empty/null. Do not guess.

    Content:
    {markdown_content}
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=CompanyIntel,
        ),
    )
    return CompanyIntel.model_validate_json(response.text)


def main():
    results = []
    for domain in TARGET_DOMAINS:
        print(f"Processing {domain}...")
        try:
            content = scrape_domain(domain)
            intel = extract_intel(domain, content)
            results.append(intel.model_dump())
            print(f"  -> Done ({domain})")
        except Exception as e:
            print(f"  -> Failed ({domain}): {e}")
            results.append({"domain": domain, "status": "failed", "error": str(e)})

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("\nSaved all results to output.json!")


if __name__ == "__main__":
    main()
