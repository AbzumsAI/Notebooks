from __future__ import annotations

import argparse
import json
from random import sample
from typing import Callable, Any
from urllib import error, request

JsonData = dict[str, Any]
PostFunc = Callable[[str, JsonData], JsonData]
DIGITS = "123456"
COURSE_URL = "https://mastermind.darkube.app"


def default_post(url: str, payload: JsonData) -> JsonData:
    data = json.dumps(payload).encode("utf-8") if payload else None
    headers = {"Content-Type": "application/json"} if payload else {}
    req = request.Request(url, data=data, headers=headers, method="POST")
    with request.urlopen(req, timeout=10) as response:
        result = json.load(response)
    if not isinstance(result, dict):
        raise ValueError("Expected an object in the API response")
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
        data = self.post(f"{self.base_url}/game", {})
        game_id = data.get("game_id")
        if not isinstance(game_id, str) or not game_id.strip():
            raise ValueError("API response did not include a game id")
        self.game_id = game_id
        return game_id

    def send_guess(self, guess: str) -> JsonData:
        if self.game_id is None:
            raise ValueError("Start a game before sending a guess")
        return self.post(
            f"{self.base_url}{self.guess_path}", {"game_id": self.game_id, "guess": validate_guess(guess)}
        )


def validate_guess(raw_value: str) -> str:
    guess = raw_value.strip()
    if len(guess) != 4 or any(digit not in DIGITS for digit in guess):
        raise ValueError("Enter four digits from 1 to 6.")
    if len(set(guess)) != 4:
        raise ValueError("Use each digit only once.")
    return guess


def feedback(secret: str, guess: str) -> tuple[int, int]:
    exact = sum(left == right for left, right in zip(secret, guess, strict=True))
    return exact, len(set(secret) & set(guess)) - exact


def offline_post(secret: str | None = None) -> PostFunc:
    if secret is not None:
        secret = validate_guess(secret)
    active_secret = None

    def post(url: str, payload: JsonData) -> JsonData:
        nonlocal active_secret
        if url.endswith("/game") and not payload:
            active_secret = secret or "".join(sample(DIGITS, 4))
            return {"game_id": "practice"}
        if not url.endswith("/guess") or active_secret is None or payload.get("game_id") != "practice":
            raise ValueError("No matching local game")
        guess = validate_guess(payload.get("guess", ""))
        exact, misplaced = feedback(active_secret, guess)
        return {"black": exact, "white": misplaced, "status": "won" if exact == 4 else "playing"}

    return post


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
        result = client.send_guess(guess)
        exact, misplaced = result.get("black"), result.get("white")
        if isinstance(exact, int) and isinstance(misplaced, int):
            write(f"Right digit and position: {exact}; right digit in another position: {misplaced}.")
        else:
            write(json.dumps(result, ensure_ascii=False))
        if result.get("status") == "won" or result.get("correct") is True or exact == 4:
            write("You solved it.")
            return True
    write("Game ended.")
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Play the four-digit Mastermind assignment.")
    parser.add_argument("--live", action="store_true", help="Use the course API instead of local practice")
    parser.add_argument("--base-url", default=COURSE_URL, help="API base URL in live mode")
    parser.add_argument("--guess-path", default="/guess", help="Guess endpoint path in live mode")
    args = parser.parse_args()
    if args.live:
        client = MastermindClient(args.base_url, guess_path=args.guess_path)
    else:
        print("Local practice mode.")
        client = MastermindClient(post=offline_post())
    try:
        run_game(client)
    except (error.URLError, TimeoutError, ValueError) as exc:
        print(f"Could not continue the game: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
