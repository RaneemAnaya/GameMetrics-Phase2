"""
GameMetrics - Phase 2
Web Scraping and Dataset Enrichment

Student: Raneem Rami Hasan Anaya
Student ID: 202410465
"""

import requests
import pandas as pd
import time
import re

from bs4 import BeautifulSoup
from urllib.robotparser import RobotFileParser
from urllib.parse import urljoin


BASE_URL = "https://sandbox.oxylabs.io"
USER_AGENT = "GameMetricsStudentProject/1.0"


def normalize_name(name):
    """Normalize game titles for matching."""

    if pd.isna(name):
        return ""

    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def check_robots_permission(url):
    """Check the website's robots.txt crawling rules."""

    robots_url = urljoin(BASE_URL, "/robots.txt")

    response = requests.get(
        robots_url,
        headers={"User-Agent": USER_AGENT},
        timeout=15
    )

    if response.status_code == 404:
        return True

    response.raise_for_status()

    parser = RobotFileParser()
    parser.parse(response.text.splitlines())

    return parser.can_fetch(USER_AGENT, url)


def scrape_games():
    """Scrape video game listings from three pages."""

    games = []
    headers = {"User-Agent": USER_AGENT}

    for page in range(1, 4):

        url = f"{BASE_URL}/products?page={page}"

        try:
            if not check_robots_permission(url):
                print("Scraping not permitted.")
                break

            response = requests.get(
                url,
                headers=headers,
                timeout=15
            )

            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            products = soup.select("a[href*='/products/']")

            page_count = 0

            for product in products:

                title = product.get_text(strip=True)

                if title and len(title) > 2:
                    games.append({
                        "Scraped_Name": title,
                        "Source_Page": page
                    })
                    page_count += 1

            print(f"Page {page} - Games found: {page_count}")

            time.sleep(2)

        except requests.exceptions.RequestException as error:
            print("Request error:", error)
            break

    scraped_df = pd.DataFrame(games)

    if not scraped_df.empty:
        scraped_df.drop_duplicates(
            subset=["Scraped_Name"],
            inplace=True
        )

    scraped_df.to_csv("Scraped_Games.csv", index=False)

    print("\nScraping completed!")
    print("Unique games collected:", len(scraped_df))

    return scraped_df


def enrich_dataset(scraped_df):
    """Merge scraped information with the main dataset."""

    main_df = pd.read_csv("GameMetrics_Enriched.csv")

    main_df["Match_Name"] = main_df["Name"].apply(normalize_name)

    scraped_df["Match_Name"] = (
        scraped_df["Scraped_Name"].apply(normalize_name)
    )

    final_df = pd.merge(
        main_df,
        scraped_df[["Match_Name", "Scraped_Name", "Source_Page"]],
        on="Match_Name",
        how="left"
    )

    final_df.drop(columns=["Match_Name"], inplace=True)

    final_df.to_csv("GameMetrics_Final.csv", index=False)

    print("\nDataset enrichment completed!")
    print("Final rows:", len(final_df))
    print(
        "Scraped matches:",
        final_df["Scraped_Name"].notna().sum()
    )
    print("Final columns:", len(final_df.columns))


if __name__ == "__main__":

    scraped_data = scrape_games()

    if not scraped_data.empty:
        enrich_dataset(scraped_data)
    else:
        print("No data collected. Enrichment skipped.")