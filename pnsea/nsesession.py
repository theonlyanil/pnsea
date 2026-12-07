# pnsea/nsesession.py

from stealthkit import StealthSession

ANY_NSE_URL = "https://www.nseindia.com/market-data/all-upcoming-issues-ipo"

custom_headers = {
    "Referer": "https://www.nseindia.com",
    "Accept": "application/json",
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
}

class NSERequestError(ConnectionError):
    """Raised when every attempt at a request to NSE fails."""

class NSESession(StealthSession):
    def __init__(self, *args, **kwargs):
        # Profile rotation on retry overwrites the NSE headers set below
        kwargs.setdefault("auto_rotate_on_blocked", False)
        super().__init__(*args, **kwargs)
        self.set_headers(custom_headers)
        self.fetch_cookies(ANY_NSE_URL)

    def fetch_cookies(self, base_url):
        # curl_cffi stores response cookies itself. Adding them again (as
        # StealthSession does) duplicates them, and NSE then resets the stream.
        self.session.get(base_url, proxies=self.proxies)
        self.cookies = self.session.cookies.get_dict()

    def request(self, method, url, **kwargs):
        response = super().request(method, url, **kwargs)
        if response is None:
            raise NSERequestError(
                f"{method} {url} failed after {self.retries} attempts"
            )
        return response

    def getHeaders(self):
        return self.session.headers
    
    def get_session_details(self):
        cookies_dict = self.cookies if isinstance(self.cookies, dict) else (self.cookies.get_dict() if hasattr(self.cookies, 'get_dict') else {})
        return {
            "headers": self.headers,
            "cookies": cookies_dict,
            "proxy": self.proxies
        }