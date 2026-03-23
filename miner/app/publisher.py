import json
import os
from collections import Counter
from typing import Iterable

import redis


class WordPublisher:
    def __init__(self) -> None:
        self.stream_name = os.getenv("REDIS_STREAM_NAME", "words")
        self.stream_maxlen = int(os.getenv("REDIS_STREAM_MAXLEN", "100000"))
        self.client = redis.Redis(
            host=os.getenv("REDIS_HOST", "redis"),
            port=int(os.getenv("REDIS_PORT", "6379")),
            decode_responses=True,
        )

    def publish(self, repository: str, words: Iterable[str]) -> int:
        counter = Counter(words)
        total_words = sum(counter.values())
        if total_words == 0:
            return 0

        self.client.xadd(
            self.stream_name,
            {
                "repository": repository,
                "counts": json.dumps(counter),
                "total_words": str(total_words),
            },
            maxlen=self.stream_maxlen,
            approximate=True,
        )
        return total_words
