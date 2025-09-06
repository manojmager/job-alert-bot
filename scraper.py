from typing import List, Dict
from playwright.async_api import async_playwright
import re

JOB_SEARCH_URL = "https://hiring.amazon.ca/app#/jobSearch"


async def _extract_jobs_from_dom(page) -> List[Dict]:
    # Try multiple selectors in case the DOM varies
    selectors = [
        '[data-test="job-card"]',
        '.job-card',
        'a[href*="jobDetail"]',  # fallback
    ]

    for sel in selectors:
        try:
            await page.wait_for_selector(sel, state="visible", timeout=8000)
            break
        except Exception:
            continue

    anchors = await page.query_selector_all('a[href*="jobDetail"]')
    jobs = []
    for a in anchors:
        href = await a.get_attribute("href") or ""
        text = await a.inner_text() or ""
        # Extract job ID
        m = re.search(r"/jobDetail/([^/?#]+)", href)
        job_id = m.group(1) if m else href
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        title = lines[0] if lines else "Amazon Job"
        location = lines[1] if len(lines) > 1 else "Ontario"
        jobs.append({
            "id": job_id,
            "title": title,
            "location": location,
            "url": href if href.startswith("http") else ("https://hiring.amazon.ca" + href),
        })

    # Deduplicate by id
    uniq = {}
    for j in jobs:
        uniq[j["id"]] = j
    return list(uniq.values())


async def fetch_jobs(locations, province, country) -> List[Dict]:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(JOB_SEARCH_URL)
        await page.wait_for_timeout(5000)

        jobs = await _extract_jobs_from_dom(page)

        await browser.close()
        return jobs
