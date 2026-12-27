# Minimum number of platforms required for a railway: solutions

[Minimum number of platforms required for a railway (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/minimum-number-of-platforms-required-for-a-railway?category=scheduling-algorithms&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** For each train, count overlapping trains at its arrival.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def findPlatform(self, Arrival: List[int], Departure: List[int]) -> int:
        n = len(Arrival)
        return max(sum(1 for j in range(n) if Arrival[j] <= Arrival[i] <= Departure[j]) for i in range(n))
```

## Approach 1: Sweep sorted arrivals and departures
**Idea.** Two pointers over the two sorted lists. Taught on Day 13.

**Why it works.** The number of platforms needed is the maximum number of trains present at once, which only changes at events; the maximum always occurs at some arrival, and processing arrivals first on ties counts inclusive intervals correctly [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def findPlatform(self, Arrival: List[int], Departure: List[int]) -> int:
        a, d = sorted(Arrival), sorted(Departure)
        i = j = cur = best = 0
        while i < len(a):
            if a[i] <= d[j]:
                cur += 1
                best = max(best, cur)
                i += 1
            else:
                cur -= 1
                j += 1
        return best
```

## Interview choice
Approach 1 [Likely]; confirm whether touching times overlap.
