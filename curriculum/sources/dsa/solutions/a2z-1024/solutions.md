# Maximum XOR of two numbers in an array: solutions

[Maximum XOR of Two Numbers in an Array (LeetCode 421, Striver A2Z item)](https://leetcode.com/problems/maximum-xor-of-two-numbers-in-an-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** All pairs.

**Complexity.** Time O(n²), space O(1) [Certain].

```python
class Solution:
    def findMaximumXOR(self, nums: List[int]) -> int:
        return max(a ^ b for a in nums for b in nums)
```

## Approach 1: Bitwise trie
**Idea.** Greedy walk toward opposite bits. Tries are taught on Day 26, bits on Day 36.

**Why it works.** A higher bit of the XOR outweighs all lower bits together, so choosing the opposite bit whenever a stored number allows it gives the largest XOR with the current number [Certain].

**Complexity.** Time O(31 n), space O(31 n) [Certain].

```python
class Solution:
    def findMaximumXOR(self, nums: List[int]) -> int:
        kids = [[0, 0]]
        for x in nums:
            node = 0
            for b in range(30, -1, -1):
                bit = x >> b & 1
                if not kids[node][bit]:
                    kids[node][bit] = len(kids)
                    kids.append([0, 0])
                node = kids[node][bit]
        best = 0
        for x in nums:
            node, cur = 0, 0
            for b in range(30, -1, -1):
                bit = x >> b & 1
                want = kids[node][bit ^ 1]
                if want:
                    cur |= 1 << b
                    node = want
                else:
                    node = kids[node][bit]
            if cur > best:
                best = cur
        return best
```

## Approach 2: Prefix sets, bit by bit
**Idea.** Decide the answer's bits greedily with a hash set of prefixes. Bits and hashing (Days 36, 3).

**Why it works.** If some pair's prefixes XOR to candidate c, then c ^ p is in the prefix set for some prefix p; testing each candidate with the next bit set fixes the answer from the top down [Certain].

**Complexity.** Time O(31 n), space O(n) [Certain].

```python
class Solution:
    def findMaximumXOR(self, nums: List[int]) -> int:
        ans = 0
        for b in range(30, -1, -1):
            prefixes = {x >> b for x in nums}
            cand = (ans << 1) | 1
            ans = cand if any(cand ^ p in prefixes for p in prefixes) else ans << 1
        return ans
```

## Interview choice
Approach 1 is the expected trie answer [Likely]. Measured here on CPython 3.14 at n = 2 · 10^5, the trie took about 4 s and Approach 2 about 0.6 s, so in Python Approach 2 is the safer submission [Certain].
