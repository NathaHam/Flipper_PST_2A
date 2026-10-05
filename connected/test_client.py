import asyncio

from pinball_client import PinballClient

async def main():
    client = PinballClient("http://127.0.0.1:8000", "flipper-pst2a")

    print(await client.send_score(1, 5000))
    print(await client.get_leaderboard(limit = 5))

asyncio.run(main())