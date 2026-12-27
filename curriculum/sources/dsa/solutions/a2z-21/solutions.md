# Find the repeating and missing number: solutions

[Find the repeating and missing number (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/find-missing-and-repeating2512/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Count each value with a scan.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def findTwoElement(self, arr: List[int]) -> List[int]:
        n = len(arr)
        rep = miss = 0
        for v in range(1, n + 1):
            c = arr.count(v)
            if c == 2:
                rep = v
            elif c == 0:
                miss = v
        return [rep, miss]
```

## Approach 1: Counting array
**Idea.** Count occurrences of each value. Counting is taught on Day 3.

**Why it works.** Exactly one value has count 2 and exactly one has count 0 [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def findTwoElement(self, arr: List[int]) -> List[int]:
        n = len(arr)
        cnt = [0] * (n + 1)
        for x in arr:
            cnt[x] += 1
        rep = cnt.index(2)
        miss = cnt.index(0, 1)
        return [rep, miss]
```

## Approach 2: Sum and sum of squares
**Idea.** Two equations in r and m.

**Why it works.** S = r − m and Q = r² − m² = (r − m)(r + m), so r + m = Q / S; solving gives r and m exactly with integers [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def findTwoElement(self, arr: List[int]) -> List[int]:
        n = len(arr)
        S = sum(arr) - n * (n + 1) // 2
        Q = sum(x * x for x in arr) - n * (n + 1) * (2 * n + 1) // 6
        r = (S + Q // S) // 2
        return [r, r - S]
```

## Interview choice
Approach 1 for speed of writing; Approach 2 when O(1) space is asked [Likely]. XOR partitioning (Day 36) is a third option.
