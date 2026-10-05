import httpx

class PinballClient:

    def __init__(self, base_url: str, machine_id : str, timeout: float = 3.0):
        self.base_url = base_url
        self.machine_id = machine_id
        self.timeout = timeout

    async def send_score(self, player_slot: int, player_score: int, player_name: str | None = None) -> dict:
        async with httpx.AsyncClient(base_url = self.base_url, timeout=self.timeout) as client:
            r = await client.post("/scores", json={
                "machine_id": self.machine_id,
                "player_slot": player_slot,
                "player_score": player_score,
                "player_name": player_name
            })
            r.raise_for_status()
            return r.json()

    async def get_leaderboard(self, limit: int = 5) -> list[dict]:
        async with httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout) as client:
            r = await client.get(
                f"/machines/{self.machine_id}/leaderboard",
                params={"limit": limit}
            )
            r.raise_for_status()
            return r.json()

