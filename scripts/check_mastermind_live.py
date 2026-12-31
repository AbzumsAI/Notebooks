from argparse import ArgumentParser
from itertools import permutations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "solutions" / "python"))
from assignment7_solution import COURSE_URL, DIGITS, MastermindAPIError, MastermindClient, feedback, read_feedback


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


def main() -> int:
    parser = ArgumentParser(description="Play one game through the Mastermind API")
    parser.add_argument("--base-url", default=COURSE_URL, help="Mastermind API base URL")
    parser.add_argument("--guess-path", default="/guess", help="Guess endpoint path")
    args = parser.parse_args()
    try:
        turns = check_game(MastermindClient(args.base_url, guess_path=args.guess_path))
    except (MastermindAPIError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    print(f"Mastermind returned a winning guess after {turns} turn(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
