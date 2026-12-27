# 128. Longest Consecutive Sequence: solutions

[LeetCode 128](https://leetcode.com/problems/longest-consecutive-sequence/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For every value, walk upward through consecutive values present in a set.

**Complexity.** Time O(n^2) on a descending run, space O(n) [Certain].

```python
class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        s = set(nums)
        best = 0
        for x in nums:
            y = x
            while y + 1 in s:
                y += 1
            best = max(best, y - x + 1)
        return best
```

## Approach 1: Hash set, walk only from run starts
**Idea.** A value starts a run exactly when its predecessor is absent; walk only from those. The membership move of Day 3.

**Why it works.** Every run has exactly one start (its minimum), so each run is walked once, and every element is stepped over by exactly one walk. Total steps are O(n) plus one predecessor check per distinct value [Certain].

**Complexity.** Time O(n) on average, space O(n) [Certain].

```python
class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        s = set(nums)
        best = 0
        for x in s:
            if x - 1 in s:
                continue
            y = x
            while y + 1 in s:
                y += 1
            best = max(best, y - x + 1)
        return best
```

## Approach 2: Sort, then scan
**Idea.** Sort, skip duplicates, and extend the current run while each value is one more than the previous. Sorting is taught on Day 13 (Python's `sort` on Day 1).

**Why it works.** In sorted order, the values of a run are contiguous apart from duplicates, so one scan sees each run as a stretch of +1 steps [Certain].

**Complexity.** Time O(n log n), space O(n) for the sorted copy [Certain]. Violates the statement's O(n) request but is often what you would write first, and it uses no hashing.

```python
class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        if not nums:
            return 0
        a = sorted(nums)
        best = cur = 1
        for i in range(1, len(a)):
            if a[i] == a[i - 1]:
                continue
            cur = cur + 1 if a[i] == a[i - 1] + 1 else 1
            best = max(best, cur)
        return best
```

## Approach 3: Run boundaries in a hash map
**Idea.** Process values one at a time; for a new value `x`, read the lengths of the runs ending at `x − 1` and starting at `x + 1`, merge them through `x`, and store the merged length at the two ends of the new run.

**Why it works.** Invariant: for every current run, the map stores its full length at both of its endpoints (interior values may hold stale lengths, but they are never read again, because a new value can only touch a run at its ends) [Certain].

**Complexity.** Time O(n) on average, space O(n) [Certain]. It handles values arriving one at a time, which Approach 1 cannot.

```python
class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        length = {}
        best = 0
        for x in nums:
            if x in length:
                continue
            left = length.get(x - 1, 0)
            right = length.get(x + 1, 0)
            total = left + right + 1
            length[x] = total
            length[x - left] = total
            length[x + right] = total
            best = max(best, total)
        return best
```

## Approach 4: Union-find on neighbouring values
**Idea.** Make each distinct value a node, union it with `x + 1` when present, and track component sizes; the largest component is the answer. Union-find is taught on Day 25.

**Why it works.** Components of the "differs by one" relation are exactly the runs of consecutive values [Certain].

**Complexity.** Time O(n·α(n)) on average, space O(n) [Certain]. Overkill here, but it is the general tool when "connected" means something more complex than +1.

```python
class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        parent = {x: x for x in nums}
        size = {x: 1 for x in parent}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for x in parent:
            if x + 1 in parent:
                a, b = find(x), find(x + 1)
                if a != b:
                    if size[a] < size[b]:
                        a, b = b, a
                    parent[b] = a
                    size[a] += size[b]
        return max((size[x] for x in parent if parent[x] == x), default=0)
```

## Interview choice
Approach 1 [Likely]: it meets the O(n) requirement, and the amortised argument ("each run is walked once from its start") is exactly what the interviewer wants to hear. Mention Approach 2 as the O(n log n) fallback and Approach 3 if asked for an online version.
