# Make transfers safe in `bank.py`

`bank.py` has an `Account` class and a `transfer()` function. Transfers are not safe:

- When the source account doesn't have enough money, `transfer()` raises `InsufficientFunds`, but the money has already moved. A failed transfer must leave both accounts, including their `history`, exactly as they were.
- The receiving account records the transfer as `("deposit", amount)`. It should record `("transfer_in", amount)`, and the sender should record `("transfer_out", amount)`.
- Transferring from an account to itself should raise `ValueError`.
- `deposit()`, `withdraw()` and `transfer()` accept zero and negative amounts. They should raise `ValueError` unless the amount is greater than zero, without changing anything.

Keep the existing names and signatures.
