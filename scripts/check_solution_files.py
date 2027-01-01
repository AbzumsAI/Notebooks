from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path
from datetime import date
import importlib.util
from http.server import BaseHTTPRequestHandler, HTTPServer
from itertools import permutations
import json
import os
import subprocess
import sys
import tempfile
from threading import Thread
from urllib import request
from unittest.mock import patch
from io import BytesIO

ROOT = Path(__file__).resolve().parents[1]
SOLUTION_ROOT = ROOT / "solutions" / "python"


def sample_input(*values: str):
    items = iter(values)

    def read(prompt: str) -> str:
        try:
            return next(items)
        except StopIteration as error:
            raise EOFError from error

    return read


def expect_value_error(action, *args) -> None:
    try:
        action(*args)
    except ValueError:
        return
    raise AssertionError(f"{action.__name__} accepted invalid input")


def load_module(name: str):
    path = SOLUTION_ROOT / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_assignment_one() -> None:
    module = load_module("assignment1_solution")
    assert round(module.calculate_bmi(70.5, 1.65), 2) == 25.9
    assert round(module.bmi_from_input(sample_input("70", "175")), 2) == 22.86
    expect_value_error(module.calculate_bmi, 70, 0)
    expect_value_error(module.calculate_bmi, float("nan"), 1.75)
    words = module.string_exercises("Jane Doe", "ID202305", "COVID-19 is mentioned.")
    assert words["First name"] == "Jane" and words["Last name"] == "Doe"
    assert words["Unique identifier"] == "DoeID202305"
    assert words["Uppercase"] == "JANE DOE" and words["Lowercase"] == "jane doe"
    assert words["Mentions COVID-19"] is True
    assert words["Updated report"] == "influenza is mentioned."
    flags = module.operator_exercises(30, 18.5, 139, 89, True)
    assert list(flags.values()) == [True, True, False, True, True, True, True, False]
    flags = module.operator_exercises(50, 25, 140, 89, False)
    assert list(flags.values()) == [True, False, True, False, False, True, True, True]
    output = []
    module.demo(sample_input("70", "175"), output.append)
    assert "Your has_diabetes is True" in output
    assert "BMI: 22.86 (float)" in output


def check_assignment_two() -> None:
    module = load_module("assignment2_solution")
    assert [module.temperature_message(value) for value in (31, 30, 20, 10)] == [
        "It's a hot day.", "It's a nice day.", "It's a bit chilly.", "It's cold outside.",
    ]
    assert module.concert_message(18, True) == "You can enter the concert."
    assert module.concert_message(18, False) == "You need a ticket to enter."
    assert module.concert_message(17, True) == "You are too young for the concert."
    assert module.parse_ticket(" false ") is False
    expect_value_error(module.parse_ticket, "no ticket")
    assert module.numbers_and_sum() == (list(range(1, 11)), 55)
    assert module.controlled_count() == [1, 2, 4, 5, 6]
    assert module.fruit_lines(["apple"]) == ["I like apple", *"Python"]
    output = []
    module.demo(sample_input("10", "18", "False"), output.append)
    assert output[:2] == ["It's cold outside.", "You need a ticket to enter."]
    assert output[-6:] == ["Sum: 55", "1", "2", "4", "5", "6"]


def check_assignment_three() -> None:
    module = load_module("assignment3_solution")
    output = []
    module.greet("Ali", output.append)
    assert module.analyze_numbers(2, 3, output.append) == 5
    assert output == ["Hello, Ali!", "Numbers: 2, 3", "The sum is odd."]
    assert module.find_a_b(10, 4) == (7, 3)
    assert module.calculate_discounted_price(100) == 94.5
    assert module.first_names(["Ada Lovelace"])[0] == "Ada"
    assert module.active_adults([{"age": 18, "active": True}, {"age": 18, "active": False}]) == [
        {"age": 18, "active": True},
    ]
    output = []
    assert module.run_divider(sample_input("x", "5", "0", "10", "3"), output.append) == 3.333
    assert "Please enter valid numeric values." in output
    assert "Denominator cannot be zero. Try again." in output
    assert output.count("Thank you for using the divider.") == 3


def check_assignment_four() -> None:
    module = load_module("assignment4_solution")
    result = module.play_turns([1, 4, 2, 5, 3])
    assert result["winner"] == "X"
    assert module.is_tie(["X", "O", "X", "X", "O", "O", "O", "X", "X"]) is True
    for line in module.WIN_LINES:
        board = module.new_board()
        for index in line:
            board[index] = "O"
        assert module.winner(board) == "O"
    output = []
    assert module.run_game(sample_input("?", " O ", "10", "one", "1", "1", "4", "2", "5", "3"), output.append) == "O"
    assert output.count("That position is out of range or already taken.") == 2
    assert output[-1] == "Winner: O"
    output = []
    draws = ("1", "2", "3", "5", "4", "7", "8", "9", "6")
    assert module.run_game(sample_input("X", *draws), output.append) is None
    assert output[-1] == "The game is a draw."


def check_assignment_five() -> None:
    module = load_module("assignment5_solution")
    with tempfile.TemporaryDirectory() as folder:
        data = module.demo(Path(folder))
        for file in ("sample.txt", "data.csv", "config.json", "mymodule.py"):
            assert (Path(folder) / file).is_file()
    assert data["squares"][3] == 9
    assert data["cubes"][5] == 125
    assert data["evens"][-1] == 20
    assert data["people"] == [
        {"Name": "Alice", "Age": "30", "Occupation": "Engineer"},
        {"Name": "Bob", "Age": "25", "Occupation": "Designer"},
    ]
    assert data["config"] == {"name": "Test", "value": 42}
    assert data["greeting"] == "Hello, Alice!"
    assert data["sqrt"] == 4.0 and 1 <= data["random"] <= 10
    assert data["date"] == date.today().isoformat()


def check_assignment_six() -> None:
    module = load_module("assignment6_solution")
    account = module.BankAccount("Mina", 100)
    assert account.deposit(50) is True
    assert account.withdraw(20) is True
    assert not account.withdraw(131)
    assert not account.deposit(float("inf"))
    assert account.balance == 130
    savings = module.SavingsAccount("Reza", 200, 0.1)
    assert savings.add_interest() == 20
    assert "Interest Rate: 10.0%" in str(savings)
    assert not module.BankAccount.validate_amount(-1)
    module.BankAccount.change_bank_name("Course Bank")
    assert savings.bank_name == "Course Bank"
    output = []
    account.show_transactions(output.append)
    assert output == ["Deposit: +$50.00", "Withdrawal: -$20.00"]


def check_assignment_seven() -> None:
    module = load_module("assignment7_solution")
    calls = []
    local = module.offline_post("1234")

    def record(url, payload):
        calls.append((url, payload))
        return local(url, payload)

    for invalid in ("1134", "2347", "123", "１２３４", None, 1234):
        expect_value_error(module.validate_guess, invalid)
    assert module.validate_guess(" 1234 ") == "1234"
    assert module.feedback("1234", "1543") == (1, 2)
    client = module.MastermindClient("https://example.test", post=record)
    expect_value_error(client.send_guess, "1234")
    output = []
    assert module.run_game(client, sample_input("1134", "1543", "1234"), output.append)
    game_id = client.game_id
    assert game_id
    assert calls == [
        ("https://example.test/game", {}),
        ("https://example.test/guess", {"game_id": game_id, "guess": "1543"}),
        ("https://example.test/guess", {"game_id": game_id, "guess": "1234"}),
    ]
    assert output[0] == "Use each digit only once." and output[-1] == "You solved it."
    assert not module.run_game(client, sample_input("quit"), output.append)
    for response in ({"correct": True}, {"black": True, "white": 1}, {"black": 2, "white": 3}):
        bad_client = module.MastermindClient(post=lambda url, data: response if data else {"game_id": "test"})
        output = []
        try:
            module.run_game(bad_client, sample_input("1234"), output.append)
        except module.MastermindAPIError as exc:
            assert "black and white" in str(exc)
            assert "You solved it." not in output
        else:
            raise AssertionError("Invalid feedback was accepted")
    with patch.object(request, "urlopen", return_value=BytesIO(b'{"game_id": "practice"}')) as send:
        assert module.default_post("https://example.test/game", {}) == {"game_id": "practice"}
        req = send.call_args.args[0]
        assert req.get_method() == "POST" and req.data is None


def check_mastermind_offline() -> None:
    module = load_module("assignment7_solution")
    with patch.object(module, "sample", side_effect=[list("1234"), list("5643")]):
        local = module.offline_post()
        first = module.MastermindClient("https://example.test", post=local)
        second = module.MastermindClient("https://example.test", post=local)
        first_id, second_id = first.start_game(), second.start_game()
    assert first_id != second_id
    assert first.send_guess("1234") == {"black": 4, "white": 0}
    assert second.send_guess("1234") == {"black": 0, "white": 2}
    assert second.send_guess("5643") == {"black": 4, "white": 0}
    try:
        local("https://example.test/guess", {"game_id": "missing", "guess": "1234"})
    except module.MastermindAPIError as exc:
        assert "No matching local game" in str(exc)
    else:
        raise AssertionError("The local API accepted an unknown game ID")

    answers = iter("".join(digits) for digits in permutations(module.DIGITS, 4))
    cli = subprocess.run(
        [sys.executable, "-S", str(SOLUTION_ROOT / "assignment7_solution.py")],
        input="1134\n" + "\n".join(answers) + "\n",
        text=True, capture_output=True, timeout=10,
    )
    assert cli.returncode == 0 and "You solved it." in cli.stdout, cli.stderr
    assert "No server is needed." in cli.stdout and "Use each digit only once." in cli.stdout

    with patch.object(module.request, "urlopen", side_effect=AssertionError("Offline game made an HTTP request")):
        client = module.local_client()
        client.start_game()
        assert all(isinstance(count, int) for count in module.read_feedback(client.send_guess("1234")))

    check = subprocess.run(
        [sys.executable, "-S", str(ROOT / "scripts" / "check_mastermind.py")],
        text=True, capture_output=True, timeout=10,
    )
    assert check.returncode == 0 and "offline check passed" in check.stdout, check.stderr


def check_mastermind_http() -> None:
    module = load_module("assignment7_solution")
    play = module.offline_post("1234")
    requests = []
    game_ids = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            size = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(size)) if size else {}
            requests.append((self.path, payload))
            if self.path == "/unavailable/guess":
                status, reply = 503, b"Try again later"
            elif self.path == "/html/guess":
                status, reply = 200, b"<html>Server maintenance</html>"
            else:
                data = play(self.path, payload)
                if self.path == "/game":
                    game_ids.append(data["game_id"])
                status, reply = 200, json.dumps(data).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(reply)))
            self.end_headers()
            self.wfile.write(reply)

        def log_message(self, *args):
            pass

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}"
            with patch.dict(os.environ, {"NO_PROXY": "127.0.0.1"}):
                cli = subprocess.run(
                    [sys.executable, str(SOLUTION_ROOT / "assignment7_solution.py"), "--live", "--base-url", url],
                    input="1543\n1234\n", text=True, capture_output=True, timeout=15,
                )
                assert cli.returncode == 0 and "You solved it." in cli.stdout, cli.stderr
                assert "Right digit and position: 1; right digit in another position: 2." in cli.stdout
                assert requests == [
                    ("/game", {}),
                    ("/guess", {"game_id": game_ids[-1], "guess": "1543"}),
                    ("/guess", {"game_id": game_ids[-1], "guess": "1234"}),
                ]
                play = module.offline_post("5643")
                requests.clear()
                check = subprocess.run(
                    [sys.executable, str(ROOT / "scripts" / "check_mastermind_live.py"), "--base-url", url],
                    text=True, capture_output=True, timeout=15,
                )
                assert check.returncode == 0 and "API check passed" in check.stdout, check.stderr
                assert requests[0] == ("/game", {})
                assert 3 <= len(requests) <= 7
                assert requests[-1] == ("/guess", {"game_id": game_ids[-1], "guess": "5643"})
                for endpoint, expected in (("/unavailable/guess", "HTTP 503"), ("/html/guess", "did not return JSON")):
                    client = module.MastermindClient(url, guess_path=endpoint)
                    client.start_game()
                    try:
                        client.send_guess("1234")
                    except module.MastermindAPIError as exc:
                        assert expected in str(exc)
                    else:
                        raise AssertionError("An invalid HTTP reply was accepted")
        finally:
            server.shutdown()
            thread.join()


def check_mastermind_all_codes() -> None:
    module = load_module("assignment7_solution")
    spec = importlib.util.spec_from_file_location("check_mastermind", ROOT / "scripts" / "check_mastermind.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load the Mastermind check")
    live_check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(live_check)
    for digits in permutations(module.DIGITS, 4):
        client = module.MastermindClient(post=module.offline_post("".join(digits)))
        assert 1 <= live_check.check_game(client) <= 6


def main() -> int:
    parser = ArgumentParser(description="Check the programming answers offline")
    parser.add_argument("--http", action="store_true", help="Also test Mastermind with a temporary loopback server")
    args = parser.parse_args()
    checks = [
        check_assignment_one,
        check_assignment_two,
        check_assignment_three,
        check_assignment_four,
        check_assignment_five,
        check_assignment_six,
        check_assignment_seven,
    ]
    for check in checks:
        check()
    check_mastermind_offline()
    check_mastermind_all_codes()
    print(f"Checked {len(checks)} solution groups offline, including all 360 Mastermind codes")
    if args.http:
        check_mastermind_http()
        print("Mastermind HTTP check passed with a temporary local server")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
