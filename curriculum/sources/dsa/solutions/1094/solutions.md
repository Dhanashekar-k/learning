# 1094. Car Pooling: solutions

[LeetCode 1094](https://leetcode.com/problems/car-pooling/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each location, sum the passengers of every trip covering it (half-open `[from, to)`).

**Complexity.** Time O(L·T) with L = 1001, space O(1) [Certain].

```python
class Solution:
    def carPooling(self, trips: List[List[int]], capacity: int) -> bool:
        for x in range(1001):
            if sum(p for p, a, b in trips if a <= x < b) > capacity:
                return False
        return True
```

## Approach 1: Difference array over locations
**Idea.** Record `+p` at each pick-up and `−p` at each drop-off; a running sum over locations gives the load. Taught on Day 6.

**Why it works.** The prefix sum of `diff` up to x equals the passengers of trips with `from ≤ x` minus those with `to ≤ x`, which is exactly the trips with `from ≤ x < to` [Certain].

**Complexity.** Time O(T + L), space O(L) [Certain].

```python
class Solution:
    def carPooling(self, trips: List[List[int]], capacity: int) -> bool:
        diff = [0] * 1002
        for p, a, b in trips:
            diff[a] += p
            diff[b] -= p
        load = 0
        for d in diff:
            load += d
            if load > capacity:
                return False
        return True
```

## Approach 2: Sorted events (sweep line)
**Idea.** Turn each trip into two events, `(from, +p)` and `(to, −p)`, sort them with drop-offs first at equal locations, and sweep. Sweeps are taught on Days 13 and 38.

**Why it works.** Processing events in location order reproduces the load changes in the order they happen; sorting `(x, −p)` before `(x, +p)` applies drop-offs before pick-ups at the same location [Certain].

**Complexity.** Time O(T log T), space O(T) [Certain]. Independent of the coordinate range, so it is the method to use when locations go up to 10^9.

```python
class Solution:
    def carPooling(self, trips: List[List[int]], capacity: int) -> bool:
        events = []
        for p, a, b in trips:
            events.append((a, p))
            events.append((b, -p))
        events.sort()
        load = 0
        for _, d in events:
            load += d
            if load > capacity:
                return False
        return True
```

## Approach 3: Sort by start, min-heap of drop-offs
**Idea.** Process trips by pick-up location; before boarding a trip, pop every trip in the heap whose drop-off is at or before this location. Heaps are taught on Day 18.

**Why it works.** Invariant: the heap holds exactly the trips on board just before the current pick-up, so the load is correct at every pick-up, and the load only increases at pick-ups [Certain].

**Complexity.** Time O(T log T), space O(T) [Certain]. The same pattern as Meeting Rooms II; it also tells you which trips are on board.

```python
import heapq

class Solution:
    def carPooling(self, trips: List[List[int]], capacity: int) -> bool:
        on_board = []
        load = 0
        for p, a, b in sorted(trips, key=lambda t: t[1]):
            while on_board and on_board[0][0] <= a:
                load -= heapq.heappop(on_board)[1]
            heapq.heappush(on_board, (b, p))
            load += p
            if load > capacity:
                return False
        return True
```

## Interview choice
Approach 1 [Likely] for the stated coordinates, since it is linear and short; say that Approach 2 is what you would use if locations were large. The detail to say aloud either way is the half-open interval: passengers leave at `to` before anyone boards there.
