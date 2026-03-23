import io
import logging
import os
import time
import zipfile
from typing import Dict, Generator, Iterable, List, Tuple

import requests
from requests import Response

LOGGER = logging.getLogger(__name__)


class GitHubClient:
    def __init__(self) -> None:
        token = os.getenv("GITHUB_TOKEN", "").strip()
        self.page_size = int(os.getenv("GITHUB_PAGE_SIZE", "10"))
        self.download_timeout = int(os.getenv("REPO_DOWNLOAD_TIMEOUT", "60"))
        self.max_archive_size_mb = int(os.getenv("MAX_ARCHIVE_SIZE_MB", "25"))
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "User-Agent": "github-method-name-miner",
            }
        )
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def iter_repositories(self) -> Generator[Dict, None, None]:
        page = 1

        while True:
            repositories = self._search_repositories(page)
            if not repositories:
                page = 1
                time.sleep(5)
                continue

            for repo in repositories:
                yield repo

            page += 1

    def _search_repositories(self, page: int) -> List[Dict]:
        params = {
            "q": "stars:>1",
            "sort": "stars",
            "order": "desc",
            "per_page": self.page_size,
            "page": page,
        }

        response = self._get(
            "https://api.github.com/search/repositories",
            params=params,
            timeout=30,
        )
        if response.status_code == 422:
            LOGGER.info("Reached GitHub search pagination limit, restarting from page 1")
            return []
        response.raise_for_status()
        payload = response.json()
        return payload.get("items", [])

    def iter_source_files(self, repo: Dict) -> Iterable[Tuple[str, str]]:
        full_name = repo["full_name"]
        archive_url = f"https://api.github.com/repos/{full_name}/zipball"
        LOGGER.info("Downloading %s (%s stars)", full_name, repo["stargazers_count"])

        response = self._get(
            archive_url,
            timeout=self.download_timeout,
            allow_redirects=True,
            stream=True,
        )
        response.raise_for_status()

        max_bytes = self.max_archive_size_mb * 1024 * 1024
        buffer = io.BytesIO()
        downloaded = 0

        for chunk in response.iter_content(chunk_size=1024 * 128):
            if not chunk:
                continue
            downloaded += len(chunk)
            if downloaded > max_bytes:
                LOGGER.warning(
                    "Skipping %s because archive exceeded %s MB",
                    full_name,
                    self.max_archive_size_mb,
                )
                return
            buffer.write(chunk)

        buffer.seek(0)
        with zipfile.ZipFile(buffer) as archive:
            for member in archive.infolist():
                if member.is_dir():
                    continue
                path = member.filename
                lowered = path.lower()
                if not (lowered.endswith(".py") or lowered.endswith(".java")):
                    continue
                if member.file_size > 1024 * 1024:
                    continue
                try:
                    content = archive.read(member).decode("utf-8")
                except UnicodeDecodeError:
                    try:
                        content = archive.read(member).decode("latin-1")
                    except UnicodeDecodeError:
                        continue
                yield path, content

    def _get(self, url: str, **kwargs) -> Response:
        while True:
            response = self.session.get(url, **kwargs)
            if not self._handle_rate_limit(response):
                return response

    @staticmethod
    def _handle_rate_limit(response: requests.Response) -> bool:
        if response.status_code != 403:
            return False

        remaining = response.headers.get("X-RateLimit-Remaining")
        reset = response.headers.get("X-RateLimit-Reset")
        if remaining != "0" or not reset:
            return False

        sleep_for = max(1, int(reset) - int(time.time()))
        LOGGER.warning("GitHub rate limit reached, sleeping %s seconds", sleep_for)
        time.sleep(sleep_for)
        return True
