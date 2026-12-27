# Maximum Xor with an element from an array: solutions

[Maximum XOR With an Element From Array (LeetCode 1707, Striver A2Z item)](https://leetcode.com/problems/maximum-xor-with-an-element-from-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Scan per query.

**Complexity.** Time O(n · q), space O(1) [Certain].

```python
class Solution:
    def maximizeXor(self, nums: List[int], queries: List[List[int]]) -> List[int]:
        return [max((x ^ v for v in nums if v <= m), default=-1) for x, m in queries]
```

## Approach 1: Offline queries with a growing bitwise trie
**Idea.** Sort by m, insert, walk. Tries Day 26, bits Day 36, sorting Day 13.

**Why it works.** Insertion order guarantees the trie holds exactly the allowed numbers; the greedy opposite-bit walk maximises XOR among the stored numbers [Certain].

**Complexity.** Time O((n + q) · 30 + sorting), space O(30 n) [Certain].

```python
class Solution:
    def maximizeXor(self, nums: List[int], queries: List[List[int]]) -> List[int]:
        nums = sorted(nums)
        order = sorted(range(len(queries)), key=lambda i: queries[i][1])
        kids = [[0, 0]]
        out = [-1] * len(queries)
        p = 0
        for qi in order:
            x, m = queries[qi]
            while p < len(nums) and nums[p] <= m:
                v, node = nums[p], 0
                for b in range(29, -1, -1):
                    bit = v >> b & 1
                    if not kids[node][bit]:
                        kids[node][bit] = len(kids)
                        kids.append([0, 0])
                    node = kids[node][bit]
                p += 1
            if p == 0:
                continue
            node, cur = 0, 0
            for b in range(29, -1, -1):
                bit = x >> b & 1
                want = kids[node][bit ^ 1]
                if want:
                    cur |= 1 << b
                    node = want
                else:
                    node = kids[node][bit]
            out[qi] = cur
        return out
```

## Interview choice
Approach 1 [Likely].
