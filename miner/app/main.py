import logging
import time

from miner_app.extractor import extract_words
from miner_app.github_client import GitHubClient
from miner_app.publisher import WordPublisher

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)

LOGGER = logging.getLogger(__name__)


def main() -> None:
    client = GitHubClient()
    publisher = WordPublisher()

    while True:
        for repo in client.iter_repositories():
            repository_name = repo["full_name"]
            all_words = []

            try:
                for path, source in client.iter_source_files(repo):
                    all_words.extend(extract_words(path, source))
                published = publisher.publish(repository_name, all_words)
            except Exception:
                LOGGER.exception("Failed processing repository %s", repository_name)
                time.sleep(2)
                continue

            LOGGER.info(
                "Published %s words from %s",
                published,
                repository_name,
            )


if __name__ == "__main__":
    main()
