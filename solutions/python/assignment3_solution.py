from __future__ import annotations


def greet(name: str, write=print) -> None:
    write(f"Hello, {name}!")


def analyze_numbers(first: int, second: int, write=print) -> int:
    total = first + second
    write(f"Numbers: {first}, {second}")
    write(f"The sum is {'even' if total % 2 == 0 else 'odd'}.")
    return total


def find_a_b(total: float, difference: float) -> tuple[float, float]:
    first = (total + difference) / 2
    second = total - first
    return first, second


def calculate_discounted_price(price: float, discount: float = 10, tax: float = 5) -> float:
    discount_amount = price * (discount / 100)
    price_after_discount = price - discount_amount
    tax_amount = price_after_discount * (tax / 100)
    return round(price_after_discount + tax_amount, 2)


def first_names(full_names: list[str]) -> list[str]:
    return list(map(lambda full_name: full_name.split()[0], full_names))


def active_adults(users: list[dict[str, object]]) -> list[dict[str, object]]:
    return list(filter(lambda user: bool(user["active"]) and int(user["age"]) >= 18, users))


def run_divider(read=input, write=print) -> float | None:
    while True:
        try:
            numerator = float(read("Enter the numerator: "))
            denominator = float(read("Enter the denominator: "))
            result = numerator / denominator
        except ValueError:
            write("Please enter valid numeric values.")
        except ZeroDivisionError:
            write("Denominator cannot be zero. Try again.")
        except EOFError:
            return None
        else:
            rounded = round(result, 3)
            write(f"Result: {rounded}")
            return rounded
        finally:
            write("Thank you for using the divider.")


def demo(write=print) -> None:
    users = [
        {"name": "Ali", "age": 17, "active": True},
        {"name": "Sara", "age": 22, "active": False},
        {"name": "Reza", "age": 19, "active": True},
    ]
    greet("Iman", write)
    write(f"Sum: {analyze_numbers(8, 2, write)}")
    write(f"Original pair: {find_a_b(10, 4)}")
    write(f"Price after discount and tax: {calculate_discounted_price(100):.2f}")
    write(f"First names: {first_names(['Alexander Fleming', 'Elizabeth Blackwell', 'Edward Jenner', 'William Osler'])}")
    write(f"Active adults: {active_adults(users)}")


if __name__ == "__main__":
    demo()
    run_divider()
