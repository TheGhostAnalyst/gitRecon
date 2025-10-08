import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def github_scan(username):
    proxies = {
        'http': 'socks5h://127.0.0.1:9050',
        'https': 'socks5h://127.0.0.1:9050'
    }
    headers = {'User-Agent': UserAgent().random}

    try:
        session = requests.session()
        session.headers.update(headers)
        session.proxies.update(proxies)

        url = f"https://github.com/{username.lower()}"

        retries = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 501, 502, 503]
        )
        adapter = HTTPAdapter(max_retries=retries)
        session.mount('http://', adapter)
        session.mount('https://', adapter)

        response = session.get(url, timeout=(3, 10))

        if response.status_code != 200:
            print(f"Failed to fetch profile for {username}, status code: {response.status_code}")
            return None

        soup = BeautifulSoup(response.text, "html.parser")

        # Find full name / alias
        alias_tag = soup.find('span', class_="p-name vcard-fullname d-block overflow-hidden")
        alias = alias_tag.text.strip() if alias_tag else "N/A"
        print(f"Found Alias: {alias}")

        # Find followers and following counts
        counts = soup.find_all('span', class_="text-bold color-fg-default")
        if counts and len(counts) >= 2:
            followers = counts[0].text.strip()
            following = counts[1].text.strip()
        else:
            followers = following = "N/A"
        print(f"Followers: {followers}")
        print(f"Following: {following}")

        # Find repositories and stars counts
        counters = soup.find_all('span', class_="Counter")
        if counters and len(counters) >= 4:
            repos = counters[0].get('title') or counters[0].text.strip()
            stars = counters[3].get('title') or counters[3].text.strip()
        else:
            repos = stars = "N/A"
        print(f"Repositories: {repos}")
        print(f"Stars: {stars}")
        location = soup.find('span', class_="p-label")
        if location:
            print(f"Country: {location.text.strip()}")
    except requests.exceptions.RequestException as e:
        print(f"Error fetching {url} : {e}")
        return None

if __name__ == "__main__":

    print("""
  ____ _ _     ____                      
 / ___(_) |_  |  _ \ ___  ___ ___  _ __  
| |  _| | __| | |_) / _ \/ __/ _ \| '_ \ 
| |_| | | |_  |  _ <  __/ (_| (_) | | | |
 \____|_|\__| |_| \_\___|\___\___/|_| |_|
""")
    username = input("\nEnter Username: ").strip()
    print('----------------------------------------')
    print(f"Summary:")
    github_scan(username)
    print('----------------------------------------')
