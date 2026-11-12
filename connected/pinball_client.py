import httpx

class PinballClient:

    def __init__(self, base_url: str, machine_id : int | None = None, timeout: float = 3.0):
        self.base_url = base_url
        self.machine_id = machine_id
        self.timeout = timeout

    async def send_score(self, player_slot: int, player_score: int, player_nickname: str | None = None) -> dict:
        async with httpx.AsyncClient(base_url = self.base_url, timeout=self.timeout) as client:
            r = await client.post("/scores", json={
                "machine_id": self.machine_id,
                "player_slot": player_slot,
                "player_score": player_score,
                "player_nickname": player_nickname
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

    async def register_machine(self, serial_number : str, model : str) -> int:
        async with httpx.AsyncClient(base_url = self.base_url, timeout=self.timeout) as client:
            r = await client.post("/machines", json={
                "serial_number": serial_number,
                "model": model
            })
            r.raise_for_status()
            self.machine_id = r.json()["id"]
            return self.machine_id


    async def create_game(self) -> dict:
        async with httpx.AsyncClient(base_url = self.base_url, timeout=self.timeout) as client:
            r = await client.post(f"/machines/{self.machine_id}/games")
            r.raise_for_status()
            return r.json()

    async def get_lobby(self, game_id: int) -> dict:
        async with httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout) as client:
            r = await client.get(f"/games/{game_id}")
            r.raise_for_status()
            return r.json()

    async def start_game(self, game_id: int) -> dict:
        async with httpx.AsyncClient(base_url = self.base_url, timeout=self.timeout) as client:
            r = await client.post(f"/games/{game_id}/start")
            r.raise_for_status()
            return r.json()