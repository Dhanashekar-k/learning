# Count subarrays with given xor K: solutions

[Count subarrays with given XOR K (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/count-subarray-with-given-xor/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Extend every start.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def subarrayXor(self, arr: List[int], k: int) -> int:
        total = 0
        for i in range(len(arr)):
            x = 0
            for j in range(i, len(arr)):
                x ^= arr[j]
                if x == k:
                    total += 1
        return total
```

## Approach 1: Prefix XOR counts
**Idea.** The prefix-sum counting pattern with XOR. Taught on Day 6.

**Why it works.** X[i] ^ X[j] is the XOR of arr[i..j − 1] because the common prefix cancels; it equals k exactly when X[i] = X[j] ^ k [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def subarrayXor(self, arr: List[int], k: int) -> int:
        seen = {0: 1}
        X = total = 0
        for x in arr:
            X ^= x
            total += seen.get(X ^ k, 0)
            seen[X] = seen.get(X, 0) + 1
        return total
```

## Interview choice
Approach 1 [Likely].
