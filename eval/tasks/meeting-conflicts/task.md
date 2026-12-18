# Fix conflict detection for meetings

`schedule.py` has `find_conflicts(meetings)`, which should report every pair of meetings that overlap in time. Meetings are `Meeting` objects from `meetings.py`, with `start` and `end` in minutes since midnight.

Problems:

1. It only compares meetings that are next to each other in the input list, so it misses most overlaps, especially when the input isn't sorted.
2. Back-to-back meetings, where one ends exactly when the next starts, are reported as conflicts. They shouldn't be.
3. `Meeting` accepts an `end` that is not after its `start`. Creating such a meeting should raise `ValueError`.

Output format: sort the meetings by `(start, end, title)`. For every pair that overlaps, add the tuple `(earlier.title, later.title)`, in that order, going through earlier meetings first and then later ones. The input list must not be modified. Keep the existing names and signatures.
