"""MongoDB async client via Motor."""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

_client: AsyncIOMotorClient | None = None


def get_client(mongodb_url: str) -> AsyncIOMotorClient:
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(mongodb_url)
    return _client


def get_db(mongodb_url: str) -> AsyncIOMotorDatabase:
    return get_client(mongodb_url)["polishcv"]


async def close_client() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None
