import os
import requests
from datetime import datetime
import re

# --------------------------
# CONFIGURATION
# --------------------------
USERNAME = "_deepak_kr"  # your LeetCode username
LANGUAGE = "java"        # only fetch Java submissions
BASE_DIR = "solutions"   # where to save the files

# GraphQL endpoint for LeetCode submissions
GRAPHQL_URL = "https://leetcode.com/graphql/"

# GraphQL query to fetch recent submissions
QUERY = '''
query recentSubmissions($username: String!) {
  recentAcSubmissions(username: $username) {
    title
    titleSlug
    timestamp
    lang
    code
    difficulty
    url
  }
}
'''

HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0"
}

# --------------------------
# HELPER FUNCTIONS
# --------------------------
def sanitize_filename(name):
    """Remove invalid characters from filename"""
    return re.sub(r'[^A-Za-z0-9\- ]+', '', name).replace(" ", "-")

def create_file_path(title, timestamp):
    """Create folder/year/date file path"""
    date_obj = datetime.utcfromtimestamp(timestamp)
    year = date_obj.strftime("%Y")
    date_str = date_obj.strftime("%m-%d")
    folder_path = os.path.join(BASE_DIR, year)
    os.makedirs(folder_path, exist_ok=True)
    filename = f"{date_str}-{sanitize_filename(title)}.java"
    return os.path.join(folder_path, filename), date_obj.strftime("%Y-%m-%d")

def write_solution_file(file_path, date_str, title, difficulty, url, code):
    """Write Java file with metadata header"""
    if os.path.exists(file_path):
        print(f"Already exists: {file_path}")
        return

    header = f"""// Problem: {title}
// Difficulty: {difficulty}
// Link: {url}
// Submission: {date_str}
// Language: Java

"""
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(header)
        f.write(code)
    print(f"Saved: {file_path}")

# --------------------------
# MAIN FUNCTION
# --------------------------
def main():
    variables = {"username": USERNAME}
    response = requests.post(
        GRAPHQL_URL,
        json={"query": QUERY, "variables": variables},
        headers=HEADERS
    )
    if response.status_code != 200:
        print("Failed to fetch submissions:", response.status_code)
        return

    data = response.json()
    submissions = data.get("data", {}).get("recentAcSubmissions", [])

    if not submissions:
        print("No recent submissions found.")
        return

    for sub in submissions:
        if sub["lang"].lower() != LANGUAGE.lower():
            continue
        file_path, date_str = create_file_path(sub["title"], sub["timestamp"])
        write_solution_file(
            file_path,
            date_str,
            sub["title"],
            sub["difficulty"],
            f"https://leetcode.com/problems/{sub['titleSlug']}/",
            sub["code"]
        )

if __name__ == "__main__":
    main()
