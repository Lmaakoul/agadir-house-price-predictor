from abc import ABC, abstractmethod
import logging
import requests
from config import REQUEST_TIMEOUT, USER_AGENT, ENABLE_NETWORK_COLLECTORS

class BaseCollector(ABC):
    source_name = "unknown"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})
        self.log = logging.getLogger(self.source_name)

    def get_html(self, url):
        if not ENABLE_NETWORK_COLLECTORS:
            raise RuntimeError(
                "Network collectors are disabled. Confirm the site's terms and "
                "permitted access first, then enable in config.py."
            )
        response = self.session.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.text

    @abstractmethod
    def collect(self):
        """Return a list of dictionaries using the project's standard schema."""
        raise NotImplementedError
