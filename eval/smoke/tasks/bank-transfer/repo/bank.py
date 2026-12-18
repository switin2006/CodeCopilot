class InsufficientFunds(Exception):
    """Raised when an account doesn't have enough money."""


class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance
        self.history = []

    def deposit(self, amount):
        self.balance += amount
        self.history.append(("deposit", amount))

    def withdraw(self, amount):
        if amount > self.balance:
            raise InsufficientFunds(f"{self.owner} has only {self.balance}")
        self.balance -= amount
        self.history.append(("withdraw", amount))


def transfer(source, target, amount):
    """Move `amount` from `source` to `target`."""
    source.balance -= amount
    target.deposit(amount)
    if source.balance < 0:
        raise InsufficientFunds(f"{source.owner} has only {source.balance + amount}")
    source.history.append(("transfer_out", amount))
