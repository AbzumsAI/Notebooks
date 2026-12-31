from __future__ import annotations

from math import isfinite


class BankAccount:
    bank_name = "First National Bank"

    def __init__(self, account_holder: str, initial_balance: float = 0.0) -> None:
        if not isfinite(initial_balance) or initial_balance < 0:
            raise ValueError("Initial balance must be finite and nonnegative")
        self.account_holder = account_holder
        self.balance = float(initial_balance)
        self.transactions: list[str] = []

    def deposit(self, amount: float) -> bool:
        if not self.validate_amount(amount):
            return False
        self.balance += amount
        self.transactions.append(f"Deposit: +${amount:.2f}")
        return True

    def withdraw(self, amount: float) -> bool:
        if not self.validate_amount(amount) or amount > self.balance:
            return False
        self.balance -= amount
        self.transactions.append(f"Withdrawal: -${amount:.2f}")
        return True

    def __str__(self) -> str:
        return f"Account Holder: {self.account_holder}, Balance: ${self.balance:.2f}"

    @classmethod
    def change_bank_name(cls, new_name: str) -> None:
        if not new_name.strip():
            raise ValueError("Bank name cannot be empty")
        cls.bank_name = new_name

    @staticmethod
    def validate_amount(amount: float) -> bool:
        return isfinite(amount) and amount > 0

    def show_transactions(self, write=print) -> None:
        for transaction in self.transactions:
            write(transaction)


class SavingsAccount(BankAccount):
    def __init__(self, account_holder: str, initial_balance: float = 0.0, interest_rate: float = 0.01) -> None:
        super().__init__(account_holder, initial_balance)
        if not isfinite(interest_rate) or interest_rate < 0:
            raise ValueError("Interest rate must be finite and nonnegative")
        self.interest_rate = interest_rate

    def add_interest(self) -> float:
        interest = self.balance * self.interest_rate
        self.balance += interest
        self.transactions.append(f"Added interest ${interest:.2f}")
        return interest

    def __str__(self) -> str:
        return f"Savings Account - {super().__str__()}, Interest Rate: {self.interest_rate:.1%}"


def demo(write=print) -> None:
    checking = BankAccount("Alice", 1000)
    other = BankAccount("Bob", 100)
    if checking.deposit(200):
        write(f"$200 deposited. New balance: ${checking.balance:.2f}")
    if not other.withdraw(200):
        write("Invalid withdrawal amount")
    checking.show_transactions(write)
    savings = SavingsAccount("Charlie", 900, 0.05)
    savings.deposit(100)
    savings.add_interest()
    BankAccount.change_bank_name("Abzums Bank")
    write(BankAccount.bank_name)
    write(str(checking))
    write(str(other))
    write(f"Is -50 valid? {BankAccount.validate_amount(-50)}")
    write(str(savings))


if __name__ == "__main__":
    demo()
