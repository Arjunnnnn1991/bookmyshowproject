import os
import redis.asyncio as redis
from dotenv import load_dotenv

load_dotenv()

r = redis.from_url(
    os.getenv('REDIS_URL', 'redis://localhost:6379'),
    decode_responses=True,
)