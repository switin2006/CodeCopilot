import pytest

from bank import Account, InsufficientFunds, transfer


def snapshot(*accounts):
    return [(a.balance, list(a.history)) for a in accounts]


def test_transfer_moves_money_and_records_history():
    alice, bob = Account("alice", 100), Account("bob", 20)
    transfer(alice, bob, 30)
    assert (alice.balance, bob.balance) == (70, 50)
    assert alice.history == [("transfer_out", 30)]
    assert bob.history == [("transfer_in", 30)]


def test_transfer_entire_balance():
    alice, bob = Account("alice", 40), Account("bob")
    transfer(alice, bob, 40)
    assert (alice.balance, bob.balance) == (0, 40)


def test_failed_transfer_changes_nothing():
    alice, bob = Account("alice", 10), Account("bob", 5)
    alice.deposit(5)
    before = snapshot(alice, bob)
    with pytest.raises(InsufficientFunds):
        transfer(alice, bob, 50)
    assert snapshot(alice, bob) == before


def test_transfer_to_self():
    alice = Account("alice", 10)
    with pytest.raises(ValueError):
        transfer(alice, alice, 5)
    assert snapshot(alice) == [(10, [])]


@pytest.mark.parametrize("amount", [0, -5])
def test_non_positive_amounts(amount):
    alice, bob = Account("alice", 10), Account("bob", 10)
    with pytest.raises(ValueError):
        alice.deposit(amount)
    with pytest.raises(ValueError):
        alice.withdraw(amount)
    with pytest.raises(ValueError):
        transfer(alice, bob, amount)
    assert snapshot(alice, bob) == [(10, []), (10, [])]


def test_deposit_and_withdraw():
    acct = Account("carol")
    acct.deposit(25)
    acct.withdraw(10)
    with pytest.raises(InsufficientFunds):
        acct.withdraw(100)
    assert acct.balance == 15
    assert acct.history == [("deposit", 25), ("withdraw", 10)]
