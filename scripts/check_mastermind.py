from argparse import ArgumentParser
from itertools import permutations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "solutions" / "python"))
from assignment7_solution import (
    COURSE_URL,
    DIGITS,
    MastermindAPIError,
    MastermindClient,
    feedback,
    local_client,
    read_feedback,
)


def check_game(client: MastermindClient) -> int:
    client.start_game()
    possible = ["".join(digits) for digits in permutations(DIGITS, 4)]
    for turn in range(1, 7):
        if not possible:
            raise MastermindAPIError("The clues do not match any four-digit code.")
        guess = possible[0]
        exact, misplaced = read_feedback(client.send_guess(guess))
        if exact == 4:
            return turn
        possible = [code for code in possible if feedback(code, guess) == (exact, misplaced)]
    raise MastermindAPIError("The game did not finish in six guesses.")


def main(argv: list[str] | None = None) -> int:
    parser = ArgumentParser(description="Solve one Mastermind game locally")
    parser.add_argument("--live", action="store_true", help="Use the course API")
    parser.add_argument("--base-url", help="Use a different API base URL")
    parser.add_argument("--guess-path", default="/guess", help="Guess endpoint path")
    args = parser.parse_args(argv)
    use_http = args.live or args.base_url is not None
    if not use_http and args.guess_path != "/guess":
        parser.error("--guess-path requires --live or --base-url")
    if use_http:
        client = MastermindClient(args.base_url or COURSE_URL, guess_path=args.guess_path)
    else:
        client = local_client()
    try:
        turns = check_game(client)
    except (MastermindAPIError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    mode = "API" if use_http else "offline"
    unit = "guess" if turns == 1 else "guesses"
    print(f"Mastermind {mode} check passed in {turns} {unit}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
