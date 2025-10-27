from __future__ import annotations
import requests
from bs4 import BeautifulSoup
import json
import time 
import csv

def scrape_reddit() -> list[dict]:
    subreddits = [
            "https://www.reddit.com/r/Python",
            "https://www.reddit.com/r/Programming",
            "https://www.reddit.com/r/learnpython"
    ]
     
    all_data = []
    for url in subreddits:
        headers = {
			    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
        }

        subreddit_name = url.split("/")[-1]
        print(f"scraping for: {subreddit_name}")

        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, "html.parser")

            subreddit_data ={
                 "subreddit" : subreddit_name,
                 "url" : url,
                 "title" : soup.title.string if soup.title else "No title",
                 "scraped_at" : time.strftime("%Y-%m-%d %H:%M:%S")
            }

            topics = []

            for heading in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"]):
                text = heading.text.strip()
                
                if text and len(text) > 3:
                    if any(keyword in text.lower() for keyword in ["python", "programming", "code", "develop"]):
                        topics.append({
                            "title" : text,
                            "type" : "python_topic"
                        })

            discussions = []
            seen_url = set()

            for link in soup.find_all("a", href=True):
                text = link.get_text(strip=True)
                href = link["href"]

                if text and len(text) > 1 and "/comments/" in href and href not in seen_url:
                    seen_url.add(href)

                    discussions.append({
                        "title" :text[:100] + "..." if len(text) > 100 else text,
                        "url": href,
                        "type" : "discussion"
                    })

            subreddit_data["python_topics"] = topics
            subreddit_data["discussions"] = discussions

            all_data.append(subreddit_data)
            time.sleep(2)
    
        except Exception as e:
            print(f"Error scraping {url}: {e}")

    return all_data


def save_scraped_data(data: list[dict], filename_json="python_topics.json", filename_csv="python_topics.csv") -> None:
    if not data:
        print("No data to save.")
        return
    
    try:
        with open(filename_json, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=True)
        print(f"Python Topics saved: {filename_json}")
    except Exception as e:
        print(f"Error saving Python Topics to JSON: {e}")

    # csv
    try:
        with open(filename_csv, 'w', newline='',  encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(["Subreddit", "Type", "Title", "URL", "Scraped_at"])

            for subreddit_data in data:
                subreddit = subreddit_data["subreddit"]
                scraped_at = subreddit_data["scraped_at"]

                for topic in subreddit_data.get("python_topics", []):
                    writer.writerow([subreddit, topic['type'], topic['title'], "", scraped_at])

                for discussion in subreddit_data.get("discussions", []):
                    writer.writerow([subreddit, discussion['type'], discussion['title'], discussion['url'], scraped_at])

        print(f"Python Topics saved: {filename_csv}")



    except Exception as e:
        print(f"Error saving Python Topics to CSV: {e}")

def main() -> None:
    data = scrape_reddit()
    
    if data:
        print(f"Processing the data...")
        total_topics = 0
        total_discussions = 0

        for subreddit_data in data:
            topics_count = len(subreddit_data.get("python_topics", []))
            discussion_count = len(subreddit_data.get("discussions", []))

            total_topics += topics_count
            total_discussions += discussion_count

        print(f"\n Total {total_topics}: Python Topics, {discussion_count} Discussions")

        save_scraped_data(data)

    else:
        print("No data to process.")


if __name__ == "__main__":
    main()