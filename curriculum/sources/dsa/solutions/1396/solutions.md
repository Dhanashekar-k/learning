# 1396. Design Underground System: solutions

[LeetCode 1396](https://leetcode.com/problems/design-underground-system/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Averages are floats; the checker compares them with a relative tolerance of 1e-9.

## Brute force
**Idea.** Store every trip and average on demand.

**Complexity.** Time O(1) per check-in or check-out and O(trips) per query, space O(trips) [Certain].

```python
class UndergroundSystem:
    def __init__(self):
        self.open = {}
        self.trips = []

    def checkIn(self, id: int, stationName: str, t: int) -> None:
        self.open[id] = (stationName, t)

    def checkOut(self, id: int, stationName: str, t: int) -> None:
        s, t0 = self.open.pop(id)
        self.trips.append((s, stationName, t - t0))

    def getAverageTime(self, startStation: str, endStation: str) -> float:
        d = [x for s, e, x in self.trips if s == startStation and e == endStation]
        return sum(d) / len(d)
```

## Approach 1: Running totals per station pair
**Idea.** Keep (total, count) per ordered pair. Hash-map design is taught on Days 3 and 45.

**Why it works.** The average of completed A→B trips is their total time over their count; checkout adds exactly one trip to exactly one pair [Certain].

**Complexity.** Time O(1) per call, space O(customers in transit + pairs) [Certain].

```python
class UndergroundSystem:
    def __init__(self):
        self.open = {}
        self.stats = {}

    def checkIn(self, id: int, stationName: str, t: int) -> None:
        self.open[id] = (stationName, t)

    def checkOut(self, id: int, stationName: str, t: int) -> None:
        s, t0 = self.open.pop(id)
        st = self.stats.setdefault((s, stationName), [0, 0])
        st[0] += t - t0
        st[1] += 1

    def getAverageTime(self, startStation: str, endStation: str) -> float:
        total, count = self.stats[(startStation, endStation)]
        return total / count
```

## Interview choice
Approach 1 [Likely].
