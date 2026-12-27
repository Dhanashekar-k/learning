# 779. K-th Symbol in Grammar: solutions

[LeetCode 779](https://leetcode.com/problems/k-th-symbol-in-grammar/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Build the rows.

**Complexity.** Time and space O(2^n) [Certain].

```python
class Solution:
    def kthGrammar(self, n: int, k: int) -> int:
        row = "0"
        for _ in range(n - 1):
            row = "".join("01" if c == "0" else "10" for c in row)
        return int(row[k - 1])
```

## Approach 1: Recurse on the parent
**Idea.** Position k comes from position ⌈k/2⌉ one row up: copied for odd k, flipped for even k. Taught on Day 15.

**Why it works.** Row n − 1's symbol at position p produces positions 2p − 1 (the same symbol) and 2p (its flip) of row n; so the parent of k is `(k + 1) // 2`, and the rule follows. The recursion ends at row 1 [Certain].

**Complexity.** Time O(n), space O(n) stack [Certain].

```python
class Solution:
    def kthGrammar(self, n: int, k: int) -> int:
        if n == 1:
            return 0
        p = self.kthGrammar(n - 1, (k + 1) // 2)
        return p if k % 2 else 1 - p
```

## Approach 2: Count the 1 bits of k − 1
**Idea.** Going from the root to position k, every step to a right child flips the symbol; the right steps are the 1 bits of k − 1 written with n − 1 bits. Bits are taught on Day 36.

**Why it works.** With 0-indexed positions, the child of position q is 2q (left) or 2q + 1 (right), so the path from the root spells k − 1 in binary; the symbol is 0 flipped once per 1 bit [Certain].

**Complexity.** Time O(1) with `int.bit_count` (O(log k) in principle), space O(1) [Certain].

```python
class Solution:
    def kthGrammar(self, n: int, k: int) -> int:
        return (k - 1).bit_count() & 1
```

## Interview choice
Approach 1 [Likely]; it shows the recursion the problem is meant to test. Mention Approach 2 as the closed form after deriving it from the recursion.
