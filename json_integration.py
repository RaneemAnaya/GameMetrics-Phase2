"""
GameMetrics - Phase 2
JSON Data Integration

Student: Raneem Rami Hasan Anaya
Student ID: 202410465
"""

import json
import pandas as pd
import re


def normalize_name(name):
    """Normalize game titles to make matching easier."""
    if pd.isna(name):
        return ""

    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def load_json_data(json_file):
    """Load and extract game information from the JSON file."""

    with open(json_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    records = []

    for game in data["games"]:

        if not isinstance(game, dict):
            continue

        release = game.get("released") or {}
        publisher = game.get("publisher") or {}
        developers = game.get("developers") or []

        developer_names = [
            dev.get("name", "")
            for dev in developers
            if isinstance(dev, dict)
        ]

        records.append({
            "JSON_Name": game.get("name"),
            "JSON_Platform": game.get("platform"),
            "JSON_Release_Year": release.get("year"),
            "JSON_Publisher": publisher.get("name"),
            "JSON_Developers": ", ".join(developer_names)
        })

    return pd.DataFrame(records)


def integrate_json(csv_file, json_file):
    """Merge JSON information with the original sales dataset."""

    sales_df = pd.read_csv(csv_file)

    json_df = load_json_data(json_file)

    sales_df["Match_Name"] = sales_df["Name"].apply(normalize_name)
    json_df["Match_Name"] = json_df["JSON_Name"].apply(normalize_name)

    platform_mapping = {
        "GEN": "Genesis",
        "SNES": "SNES",
        "NES": "NES",
        "GB": "GB",
        "TG16": "TG16",
        "TGCD": "TGCD"
    }

    sales_df["Match_Platform"] = (
        sales_df["Platform"].replace(platform_mapping)
    )

    merged_df = pd.merge(
        sales_df,
        json_df,
        left_on=["Match_Name", "Match_Platform"],
        right_on=["Match_Name", "JSON_Platform"],
        how="left"
    )

    merged_df.drop(
        columns=["Match_Name", "Match_Platform"],
        inplace=True
    )

    merged_df.to_csv("GameMetrics_Enriched.csv", index=False)

    print("JSON integration completed!")
    print("Original rows:", len(sales_df))
    print("Enriched rows:", len(merged_df))
    print("JSON matches:", merged_df["JSON_Name"].notna().sum())

    return merged_df


if __name__ == "__main__":

    result = integrate_json(
        "Video_Game_Sales.csv",
        "games.json"
    )
    
    
    
    
    