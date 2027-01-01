from __future__ import annotations

import argparse
import json
from random import sample
from typing import Callable, Any
from urllib import error, parse, request
from uuid import uuid4

JsonData = dict[str, Any]
PostFunc = Callable[[str, JsonData], JsonData]
DIGITS = "123456"
COURSE_URL = "https://mastermind.darkube.app"


class MastermindAPIError(RuntimeError):
    pass


def default_post(url: str, payload: JsonData) -> JsonData:
    data = json.dumps(payload).encode("utf-8") if payload else None
    headers = {"Content-Type": "application/json"} if payload else {}
    req = request.Request(url, data=data, headers=headers, method="POST")
    path = parse.urlsplit(url).path
    try:
        with request.urlopen(req, timeout=10) as response:
            result = json.load(response)
    except error.HTTPError as exc:
        exc.close()
        raise MastermindAPIError(f"POST {path} returned HTTP {exc.code}.") from exc
    except OSError as exc:
        if isinstance(getattr(exc, "reason", exc), TimeoutError):
            raise MastermindAPIError(f"POST {path} timed out. Check the API address and network.") from exc
        raise MastermindAPIError(f"Could not reach the Mastermind API for POST {path}.") from exc
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise MastermindAPIError(f"POST {path} did not return JSON.") from exc
    if not isinstance(result, dict):
        raise MastermindAPIError(f"POST {path} did not return a JSON object.")
    return result


class MastermindClient:
    def __init__(
        self, base_url: str = COURSE_URL, post: PostFunc = default_post, *, guess_path: str = "/guess"
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.post = post
        self.guess_path = "/" + guess_path.lstrip("/")
        self.game_id: str | None = None

    def start_game(self) -> str:
        self.game_id = None
        data = self.post(f"{self.base_url}/game", {})
        game_id = data.get("game_id")
        if not isinstance(game_id, str) or not game_id.strip():
            raise MastermindAPIError("The game response did not include a game ID.")
        self.game_id = game_id
        return game_id

    def send_guess(self, guess: str) -> JsonData:
        if self.game_id is None:
            raise ValueError("Start a game before sending a guess")
        return self.post(
            f"{self.base_url}{self.guess_path}", {"game_id": self.game_id, "guess": validate_guess(guess)}
        )


def validate_guess(raw_value: object) -> str:
    if not isinstance(raw_value, str):
        raise ValueError("Enter four digits from 1 to 6.")
    guess = raw_value.strip()
    if len(guess) != 4 or any(digit not in DIGITS for digit in guess):
        raise ValueError("Enter four digits from 1 to 6.")
    if len(set(guess)) != 4:
        raise ValueError("Use each digit only once.")
    return guess


def feedback(secret: str, guess: str) -> tuple[int, int]:
    exact = sum(left == right for left, right in zip(secret, guess, strict=True))
    return exact, len(set(secret) & set(guess)) - exact


def read_feedback(result: JsonData) -> tuple[int, int]:
    exact, misplaced = result.get("black"), result.get("white")
    if type(exact) is not int or type(misplaced) is not int or not (0 <= exact <= 4 and 0 <= misplaced <= 4 - exact):
        raise MastermindAPIError("The guess response needs valid black and white counts.")
    return exact, misplaced


def offline_post(secret: str | None = None) -> PostFunc:
    if secret is not None:
        secret = validate_guess(secret)
    games: dict[str, str] = {}

    def post(url: str, payload: JsonData) -> JsonData:
        path = parse.urlsplit(url).path
        if path.endswith("/game") and not payload:
            game_id = uuid4().hex
            games[game_id] = secret or "".join(sample(DIGITS, 4))
            return {"game_id": game_id}
        if not path.endswith("/guess"):
            raise MastermindAPIError("The local game only accepts game and guess requests.")
        game_id = payload.get("game_id")
        if not isinstance(game_id, str) or game_id not in games:
            raise MastermindAPIError("No matching local game.")
        guess = validate_guess(payload.get("guess", ""))
        exact, misplaced = feedback(games[game_id], guess)
        return {"black": exact, "white": misplaced}

    return post


def local_client() -> MastermindClient:
    return MastermindClient("http://mastermind.invalid", post=offline_post())


def prompt_guess(read=input, write=print) -> str | None:
    while True:
        try:
            raw = read("Guess four distinct digits from 1 to 6, or type quit: ")
        except (EOFError, KeyboardInterrupt):
            return None
        if raw.strip().lower() == "quit":
            return None
        try:
            return validate_guess(raw)
        except ValueError as exc:
            write(str(exc))


def run_game(client: MastermindClient, read=input, write=print) -> bool:
    client.start_game()
    while (guess := prompt_guess(read, write)) is not None:
        exact, misplaced = read_feedback(client.send_guess(guess))
        write(f"Right digit and position: {exact}; right digit in another position: {misplaced}.")
        if exact == 4:
            write("You solved it.")
            return True
    write("Game ended.")
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Play the four-digit Mastermind assignment.")
    parser.add_argument("--live", action="store_true", help="Use the course API instead of local practice")
    parser.add_argument("--base-url", help="Play using a different API base URL")
    parser.add_argument("--guess-path", default="/guess", help="Guess endpoint path in live mode")
    args = parser.parse_args()
    if args.live or args.base_url is not None:
        client = MastermindClient(args.base_url or COURSE_URL, guess_path=args.guess_path)
    else:
        if args.guess_path != "/guess":
            parser.error("--guess-path requires --live or --base-url")
        print("Local practice. No server is needed.")
        client = local_client()
    try:
        run_game(client)
    except (MastermindAPIError, ValueError) as exc:
        print(f"Could not continue the game: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
