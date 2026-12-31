from __future__ import annotations


def temperature_message(temperature: int) -> str:
    if temperature > 30:
        return "It's a hot day."
    if temperature > 20:
        return "It's a nice day."
    if temperature > 10:
        return "It's a bit chilly."
    return "It's cold outside."


def concert_message(age: int, has_ticket: bool) -> str:
    if age >= 18:
        if has_ticket:
            return "You can enter the concert."
        return "You need a ticket to enter."
    return "You are too young for the concert."


def parse_ticket(value: str) -> bool:
    answer = value.strip().lower()
    if answer in {"true", "false"}:
        return answer == "true"
    raise ValueError("Enter True or False for the ticket.")


def fruit_lines(fruits: list[str]) -> list[str]:
    lines = []
    for fruit in fruits:
        lines.append(f"I like {fruit}")
    for letter in "Python":
        lines.append(letter)
    return lines


def numbers_and_sum() -> tuple[list[int], int]:
    numbers, total = [], 0
    for number in range(1, 11):
        numbers.append(number)
        total += number
    return numbers, total


def controlled_count() -> list[int]:
    count = 0
    printed: list[int] = []
    while True:
        count += 1
        if count == 3:
            continue
        if count == 7:
            break
        printed.append(count)
    return printed


def demo(read=input, write=print) -> None:
    write(temperature_message(int(read("Temperature: "))))
    age = int(read("Age: "))
    write(concert_message(age, parse_ticket(read("Do you have a ticket? Enter True or False: "))))
    for line in fruit_lines(["apple", "banana", "orange", "grape", "melon"]):
        write(line)
    numbers, total = numbers_and_sum()
    for number in numbers:
        write(str(number))
    write(f"Sum: {total}")
    for count in controlled_count():
        write(str(count))


if __name__ == "__main__":
    try:
        demo()
    except ValueError as exc:
        print(exc)
