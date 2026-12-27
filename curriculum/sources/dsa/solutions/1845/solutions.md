# 1845. Seat Reservation Manager: solutions

[LeetCode 1845](https://leetcode.com/problems/seat-reservation-manager/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Scan a boolean array.

**Complexity.** Time O(n) per reserve and O(1) per unreserve, space O(n) [Certain].

```python
class SeatManager:
    def __init__(self, n: int):
        self.taken = [False] * (n + 1)

    def reserve(self) -> int:
        s = 1
        while self.taken[s]:
            s += 1
        self.taken[s] = True
        return s

    def unreserve(self, seatNumber: int) -> None:
        self.taken[seatNumber] = False
```

## Approach 1: Heap of returned seats plus a fresh counter
**Idea.** Fresh seats come in order; only returned seats need a heap. Heaps are taught on Day 18.

**Why it works.** Invariant: the free seats are the heap's entries together with all seats ≥ next_fresh, and every heap entry is < next_fresh (a seat can only be returned after it was handed out). So the smallest free seat is the heap top if the heap is non-empty, else next_fresh [Certain].

**Complexity.** Time O(log n) per call, space O(n) [Certain].

```python
import heapq

class SeatManager:
    def __init__(self, n: int):
        self.heap = []
        self.next_fresh = 1

    def reserve(self) -> int:
        if self.heap:
            return heapq.heappop(self.heap)
        self.next_fresh += 1
        return self.next_fresh - 1

    def unreserve(self, seatNumber: int) -> None:
        heapq.heappush(self.heap, seatNumber)
```

## Approach 2: Heap of all seats
**Idea.** Start with every seat in a heap.

**Why it works.** The heap always holds exactly the free seats [Certain].

**Complexity.** Time O(n) to build, O(log n) per call; space O(n) [Certain].

```python
import heapq

class SeatManager:
    def __init__(self, n: int):
        self.heap = list(range(1, n + 1))

    def reserve(self) -> int:
        return heapq.heappop(self.heap)

    def unreserve(self, seatNumber: int) -> None:
        heapq.heappush(self.heap, seatNumber)
```

## Interview choice
Approach 2 first for simplicity, then Approach 1 as the refinement [Likely].
