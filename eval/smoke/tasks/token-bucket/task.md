# Implement a token-bucket rate limiter

Implement `TokenBucket` in `ratelimit.py`.

- `TokenBucket(rate, capacity, clock=time.monotonic)`: the bucket holds at most `capacity` tokens and starts full. It refills continuously at `rate` tokens per second, never going above `capacity`. `clock` is a function returning the current time in seconds; tests pass in a fake clock. Raise `ValueError` if `rate` or `capacity` is not greater than zero.
- `allow(tokens=1)`: if at least `tokens` tokens are available, remove them and return `True`. Otherwise return `False` and remove nothing. Raise `ValueError` if `tokens` is not greater than zero or is more than `capacity`.
- `available`: a read-only property giving the current number of tokens as a float, including any refill up to now.

Fractional tokens count: with `rate=2`, a quarter of a second adds half a token. Keep the class name and signatures.
