"""
api_client.py
─────────────
A reusable, production-ready HTTP API client with:
  - Retry with exponential backoff
  - Rate limiting
  - Authentication (Bearer token / API key)
  - Response validation
  - Structured error handling

Usage:
    pip install httpx python-dotenv
    python api_client.py
"""

import os
import time
import json
import logging
from typing import Any
from pathlib import Path
import httpx
from dotenv import load_dotenv

load_dotenv()
log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")


class APIError(Exception):
    def __init__(self, status: int, message: str, response_body: Any = None):
        self.status = status
        self.message = message
        self.response_body = response_body
        super().__init__(f"HTTP {status}: {message}")


class APIClient:
    """
    Reusable API client with retry, auth, and error handling.

    Usage:
        client = APIClient(
            base_url="https://api.example.com",
            api_key=os.getenv("API_KEY"),
        )
        data = client.get("/users", params={"page": 1})
        result = client.post("/orders", json={"item_id": 42})
    """

    def __init__(
        self,
        base_url: str,
        api_key: str = None,
        bearer_token: str = None,
        max_retries: int = 3,
        timeout: float = 30.0,
        rate_limit_delay: float = 0.5,  # seconds between requests
    ):
        self.base_url = base_url.rstrip("/")
        self.max_retries = max_retries
        self.timeout = timeout
        self.rate_limit_delay = rate_limit_delay
        self._last_request_time = 0.0

        # Build default headers
        self._headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if api_key:
            self._headers["X-API-Key"] = api_key
        if bearer_token:
            self._headers["Authorization"] = f"Bearer {bearer_token}"

    def _wait_for_rate_limit(self):
        elapsed = time.time() - self._last_request_time
        if elapsed < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - elapsed)
        self._last_request_time = time.time()

    def _request(self, method: str, path: str, **kwargs) -> Any:
        url = f"{self.base_url}/{path.lstrip('/')}"
        self._wait_for_rate_limit()

        for attempt in range(1, self.max_retries + 1):
            try:
                log.debug(f"{method} {url}")
                resp = httpx.request(
                    method, url,
                    headers=self._headers,
                    timeout=self.timeout,
                    **kwargs,
                )

                # Handle rate limit response
                if resp.status_code == 429:
                    retry_after = int(resp.headers.get("Retry-After", 5))
                    log.warning(f"Rate limited. Waiting {retry_after}s…")
                    time.sleep(retry_after)
                    continue

                # Raise on client/server errors
                if resp.status_code >= 400:
                    try:
                        body = resp.json()
                    except Exception:
                        body = resp.text
                    raise APIError(resp.status_code, resp.reason_phrase, body)

                # Return parsed JSON or raw text
                if resp.headers.get("content-type", "").startswith("application/json"):
                    return resp.json()
                return resp.text

            except (httpx.TimeoutException, httpx.NetworkError) as e:
                log.warning(f"Attempt {attempt}/{self.max_retries} failed: {e}")
                if attempt == self.max_retries:
                    raise
                time.sleep(2 ** attempt)  # exponential backoff

    def get(self, path: str, params: dict = None) -> Any:
        return self._request("GET", path, params=params)

    def post(self, path: str, json: dict = None, data: dict = None) -> Any:
        return self._request("POST", path, json=json, data=data)

    def put(self, path: str, json: dict = None) -> Any:
        return self._request("PUT", path, json=json)

    def patch(self, path: str, json: dict = None) -> Any:
        return self._request("PATCH", path, json=json)

    def delete(self, path: str) -> Any:
        return self._request("DELETE", path)


# ── Example: GitHub API ───────────────────────────────────────────────────────
def demo_github_api():
    """Demonstrate the client with GitHub's public API (no auth needed)."""
    client = APIClient(base_url="https://api.github.com")

    # Get trending Python repos
    print("🐙 GitHub API Demo\n")
    data = client.get("/search/repositories", params={
        "q": "language:python stars:>10000",
        "sort": "stars",
        "order": "desc",
        "per_page": 5,
    })

    print(f"Found {data['total_count']:,} repos. Top 5:\n")
    for i, repo in enumerate(data["items"], 1):
        print(f"{i}. {repo['full_name']}")
        print(f"   ⭐ {repo['stargazers_count']:,}  |  {repo['description'] or 'No description'[:60]}")
        print()

    # Get a specific user
    user = client.get("/users/torvalds")
    print(f"👤 Linus Torvalds: {user['public_repos']} public repos, "
          f"{user['followers']:,} followers")


# ── Example: OpenWeather API ─────────────────────────────────────────────────
def demo_weather_api():
    """Fetch weather data using an API key."""
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        print("⚠️  Set OPENWEATHER_API_KEY in .env to run weather demo")
        return

    client = APIClient(
        base_url="https://api.openweathermap.org/data/2.5",
        api_key=api_key,
    )

    # Note: OpenWeather uses ?appid= not X-API-Key, so we pass it as param
    weather = httpx.get(
        "https://api.openweathermap.org/data/2.5/weather",
        params={"q": "Ho Chi Minh City", "appid": api_key, "units": "metric"},
    ).json()

    print(f"\n🌤️  Weather in {weather['name']}:")
    print(f"   {weather['weather'][0]['description'].capitalize()}")
    print(f"   🌡️  {weather['main']['temp']}°C  (feels like {weather['main']['feels_like']}°C)")
    print(f"   💧 Humidity: {weather['main']['humidity']}%")


if __name__ == "__main__":
    demo_github_api()
    demo_weather_api()
