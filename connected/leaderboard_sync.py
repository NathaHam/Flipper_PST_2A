import httpx
import asyncio

from mpf.core.custom_code import CustomCode

from connected.pinball_client import PinballClient

API_URL = "http://10.34.19.50:8000"
NB_RANK = 15
SERIAL_NUMBER = "prototype_1"
MODEL = "prototype"

class LeaderboardSync(CustomCode):

    def on_load(self):
        self.client = PinballClient(API_URL)
        self.machine.events.add_handler("reset_complete", self._on_reset_complete)
        self.machine.events.add_handler("game_ended", self._on_game_ended)
        self.machine.events.add_handler("game_started", self.on_game_started)
        self.machine.events.add_handler("player_added", self.player_added)
        self.info_log("Connected Pinball loaded (%s)", API_URL)
        self.game_id = None
        self.lobby_nicknames = {}

    def _on_reset_complete(self, **kwargs):
        self.machine.clock.loop.create_task(self._startup())

    def _on_game_ended(self, **kwargs):
        if not self.machine.game:
            return
        results = [(p.number, p.score, p.initials or None) for p in self.machine.game.player_list]
        self.machine.clock.loop.create_task(self._upload_and_sync(results))
        self.lobby_nicknames = {}

    def on_game_started(self, **kwargs):
        self.machine.clock.loop.create_task(self.game_started())

    def player_added(self, player, num, **kwargs):
        if num in self.lobby_nicknames:
            player["nickname"] = self.lobby_nicknames[num]

    async def game_started(self):
        if self.game_id is None:
            return
        game_id = self.game_id
        self.game_id = None
        
        try:
            lobby = await self.client.start_game(game_id)
        except httpx.HTTPError as e:
            self.warning_log("Start game update failed : %s", e)
            return
        else:
            self.lobby_nicknames = {}
            for player in lobby["players"]:
                self.lobby_nicknames[player["slot"]] = player["nickname"]

            if 1 in self.lobby_nicknames:
                self.machine.game.player_list[0]["nickname"] = self.lobby_nicknames[1]

            for i in range(len(lobby["players"]) - 1):
                self.machine.game.request_player_add()
            

    async def _startup(self):
        if not await self._ensure_registered() :
            return
        
        await self._sync_leaderboard()

        try:
            lobby = await self.client.create_game()
        except httpx.HTTPError as e:
            self.warning_log("Unable to create game : %s", e)
            return

        self.machine.variables.set_machine_var(name = "pair_url", value = lobby["pair_url"])
        self.game_id = lobby["id"]
        await self.refresh_lobby()

    async def refresh_lobby(self):
        while self.game_id is not None:
            try:
                lobby = await self.client.get_lobby(self.game_id)
            except httpx.HTTPError as e:
                self.warning_log("Lobby update failed : %s", e)
            else:
                self.machine.variables.set_machine_var(name = "pair_url", value = lobby["pair_url"])

                for player in lobby["players"]:
                    self.machine.variables.set_machine_var(name = f"lobby_player_{player['slot']}", value = f"Player {player['slot']} : {player['nickname']}")
                for i in range(len(lobby['players']) + 1, 5):
                    self.machine.variables.set_machine_var(name = f"lobby_player_{i}", value = "Not Connected")

            await asyncio.sleep(2)
            

    async def _upload_and_sync(self, results):

        if not await self._ensure_registered() :
            return
        
        for number, score, nickname in results:
            if score <= 0:
                continue
            try:
                await self.client.send_score(number, score, nickname)
            except httpx.RequestError as e:
                self.warning_log("Impossible to send score, the API is not reachable : %s", e)
                return
            except httpx.HTTPStatusError as e:
                self.warning_log("Impossible to send player score due to an exception : %s", e)
                continue
        await self._sync_leaderboard()

    async def _sync_leaderboard(self):
        try:
            board = await self.client.get_leaderboard(limit = NB_RANK)
        except httpx.HTTPError as e:
            self.warning_log("API not available : %s", e)
            return

        self.info_log("=====Online rank=====")

        for rang in range(1 , NB_RANK + 1):
            self.machine.variables.set_machine_var(name=f"online{rang}_name", value="")
            self.machine.variables.set_machine_var(name=f"online{rang}_score", value="")

        for rang, s in enumerate(board, start = 1):
            
            self.machine.variables.set_machine_var(name=f"online{rang}_rank", value=rang)
            self.machine.variables.set_machine_var(name=f"online{rang}_score", value=s["player_score"])

            if s["player_nickname"]:
                self.info_log("%d. Player %s : %s", rang, s["player_nickname"], s["player_score"])
                self.machine.variables.set_machine_var(name=f"online{rang}_name", value=s["player_nickname"])
                
            else:
                self.info_log("%d. %s", rang, s["player_score"])

    async def _ensure_registered(self) -> bool:
        if self.client.machine_id is not None:
            return True
        try:
            machine_id = await self.client.register_machine(serial_number = SERIAL_NUMBER, model = MODEL)
        except httpx.HTTPError as e:
            self.warning_log("Machine registration failed : %s", e)
            return False

        self.info_log("Machine registered with id : %d", machine_id)
        return True

   

