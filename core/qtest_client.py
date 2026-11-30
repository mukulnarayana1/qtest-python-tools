import os
from urllib.parse import urlparse

import requests


class QTestClient:
    """Small shared HTTP client for qTest REST API calls."""

    def __init__(self):
        base_url = os.environ.get("QTEST_BASE_URL", "").strip().rstrip("/")
        token = os.environ.get("QTEST_API_TOKEN", "").strip()

        if not base_url or not token:
            raise RuntimeError(
                "Missing QTEST_BASE_URL or QTEST_API_TOKEN environment variable."
            )

        parsed = urlparse(base_url)
        if parsed.scheme != "https" or not parsed.netloc:
            raise RuntimeError("QTEST_BASE_URL must be a valid HTTPS URL.")

        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        })

    def request(self, method, endpoint, *, params=None, payload=None):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        response = self.session.request(
            method=method.upper(),
            url=url,
            params=params,
            json=payload,
            timeout=(15, 90),
        )

        if not response.ok:
            # Avoid including request headers/tokens in error output.
            body = response.text[:2000]
            raise RuntimeError(
                f"qTest API returned HTTP {response.status_code} "
                f"for {method.upper()} {endpoint}: {body}"
            )

        if response.status_code == 204 or not response.content:
            return {"status": "success", "http_status": response.status_code}

        content_type = response.headers.get("Content-Type", "")
        if "json" in content_type.lower():
            return response.json()

        return {
            "status": "success",
            "http_status": response.status_code,
            "text": response.text[:5000],
        }

    def get(self, endpoint, params=None):
        return self.request("GET", endpoint, params=params)
