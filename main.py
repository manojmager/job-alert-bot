import asyncio
import json
import os
import time
import webbrowser
from typing import Dict, List

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from scraper import fetch_jobs
from notifier import TelegramNotifier
from storage import load_seen_ids, save_seen_ids


class Config(BaseModel):
    locations: list[str] = Field(default_factory=lambda: ["London", "St. Thomas"])
    province: str = "Ontario"
    country: str = "Canada"
    poll_interval_seconds: int = 60
    job_keywords_any: list[str] = Field(default_factory=lambda: ["warehouse", "fulfillment", "associate"])
    open_links_on_alert: bool = True


def load_config() -> Config:
    data = json.loads(open("config.json", "r", encoding="utf-8").read())
    return Config(**data)


def job_matches_keywords(job: Dict, keywords_any: list[str]) -> bool:
    if not keywords_any:
        return True
    title = job.get("title", "").lower()
    loc = job.get("location", "").lower()
    combined = f"{title} {loc}"
    return any(k.lower() in combined for k in keywords_any)


async def poll_once(cfg: Config) -> List[Dict]:
    try:
        return await fetch_jobs(cfg.locations, cfg.province, cfg.country)
    except Exception as e:
        print(f"Fetch jobs failed: {e}")
        return []

async def main():
    load_dotenv()
    cfg = load_config()

    notifier = TelegramNotifier()
    seen = load_seen_ids()

    print("Starting Amazon job notifier...")
    print(f"Locations: {', '.join(cfg.locations)} | Poll: {cfg.poll_interval_seconds}s")

    # ✅ Send a dummy test job on startup
    dummy_job = {
        "id": "test-12345",
        "title": "Amazon Warehouse Associate (TEST JOB)",
        "location": "London, Ontario",
        "url": "https://hiring.amazon.ca/app#/jobDetail/fake"
    }
    await notifier.send(
        f"🔔 <b>New Amazon Job</b>\n"
        f"🏷️ <b>{dummy_job['title']}</b>\n"
        f"📍 {dummy_job['location']}\n"
        f"🔗 <a href='{dummy_job['url']}'>Apply Now</a>",
        disable_web_page_preview=True
    )

    # Main loop
    while True:
        try:
            jobs = await poll_once(cfg)
            print(f"Fetched {len(jobs)} jobs")
            new_jobs = [j for j in jobs if j.get("id") not in seen and job_matches_keywords(j, cfg.job_keywords_any)]

            if new_jobs:
                for j in new_jobs:
                    seen.add(j["id"])
                    msg = (
                        f"🔔 <b>New Amazon Job</b>\n"
                        f"🏷️ <b>{j.get('title','')}</b>\n"
                        f"📍 {j.get('location','')}\n"
                        f"🔗 <a href='{j.get('url','')}'>Apply Now</a>"
                    )
                    await notifier.send(msg, disable_web_page_preview=True)

                    if cfg.open_links_on_alert and j.get("url"):
                        try:
                            webbrowser.open(j["url"])
                        except Exception:
                            pass

                save_seen_ids(seen)
            else:
                print("No new jobs.")

        except Exception as e:
            print(f"Error in loop: {e}")

        time.sleep(int(cfg.poll_interval_seconds))


if __name__ == "__main__":
    asyncio.run(main())
