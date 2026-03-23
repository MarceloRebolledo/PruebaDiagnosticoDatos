import json
import os
from collections import Counter
from typing import Tuple

import redis


class StreamConsumer:
    def __init__(self) -> None:
        self.stream_name = os.getenv("REDIS_STREAM_NAME", "words")
        self.client = redis.Redis(
            host=os.getenv("REDIS_HOST", "redis"),
            port=int(os.getenv("REDIS_PORT", "6379")),
            decode_responses=True,
        )

    def load_updates(self, last_id: str) -> Tuple[str, Counter, int]:
        try:
            response = self.client.xread({self.stream_name: last_id}, count=250, block=50)
        except redis.RedisError:
            return last_id, Counter(), 0
        if not response:
            return last_id, Counter(), 0

        counter = Counter()
        repos_processed = 0
        newest_id = last_id

        for _, messages in response:
            for message_id, fields in messages:
                newest_id = message_id
                counter.update(json.loads(fields["counts"]))
                repos_processed += 1

        return newest_id, counter, repos_processed
