class InsufficientFunds(Exception):
    """Raised when an account doesn't have enough money."""


def _check_amount(amount):
    if not amount > 0:
        raise ValueError(f"amount must be greater than zero, got {amount!r}")


class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance
        self.history = []

    def deposit(self, amount):
        _check_amount(amount)
        self.balance += amount
        self.history.append(("deposit", amount))

    def withdraw(self, amount):
        _check_amount(amount)
        if amount > self.balance:
            raise InsufficientFunds(f"{self.owner} has only {self.balance}")
        self.balance -= amount
        self.history.append(("withdraw", amount))


def transfer(source, target, amount):
    """Move `amount` from `source` to `target`."""
    _check_amount(amount)
    if source is target:
        raise ValueError("cannot transfer to the same account")
    if amount > source.balance:
        raise InsufficientFunds(f"{source.owner} has only {source.balance}")
    source.balance -= amount
    target.balance += amount
    source.history.append(("transfer_out", amount))
    target.history.append(("transfer_in", amount))
