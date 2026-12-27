# Left Rotate Array by K Places: solutions

[Left Rotate Array by K Places (Striver A2Z item; links to LeetCode 189)](https://leetcode.com/problems/rotate-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker returns the list after the call.

## Brute force
**Idea.** Slice and write back.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def rotateLeft(self, nums: List[int], k: int) -> None:
        k %= len(nums)
        nums[:] = nums[k:] + nums[:k]
```

## Approach 1: Three reversals
**Idea.** Reverse the two blocks, then the whole array.

**Why it works.** (Aʳ Bʳ)ʳ = B A, so the three reversals turn A B into B A, which is the left rotation by |A| = k [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def rotateLeft(self, nums: List[int], k: int) -> None:
        def rev(i, j):
            while i < j:
                nums[i], nums[j] = nums[j], nums[i]
                i += 1
                j -= 1

        n = len(nums)
        k %= n
        rev(0, k - 1)
        rev(k, n - 1)
        rev(0, n - 1)
```

## Approach 2: Cycle (juggling) moves
**Idea.** Follow each cycle of positions i → i − k (mod n); there are gcd(n, k) cycles.

**Why it works.** The map i ↦ (i + k) mod n splits positions into gcd(n, k) cycles of equal length; moving each value one step along its cycle places every element exactly once [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
from math import gcd

class Solution:
    def rotateLeft(self, nums: List[int], k: int) -> None:
        n = len(nums)
        k %= n
        if k == 0:
            return
        for start in range(gcd(n, k)):
            tmp = nums[start]
            i = start
            while True:
                j = (i + k) % n
                if j == start:
                    break
                nums[i] = nums[j]
                i = j
            nums[i] = tmp
```

## Interview choice
Approach 1 [Likely]; it is short and easy to prove.
