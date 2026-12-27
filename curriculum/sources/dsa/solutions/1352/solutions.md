# 1352. Product of the Last K Numbers: solutions

[LeetCode 1352](https://leetcode.com/problems/product-of-the-last-k-numbers/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Store everything; multiply the last k per query.

**Complexity.** Time O(1) per `add`, O(k) per `getProduct`; space O(n) [Certain].

```python
class ProductOfNumbers:
    def __init__(self):
        self.nums = []

    def add(self, num: int) -> None:
        self.nums.append(num)

    def getProduct(self, k: int) -> int:
        p = 1
        for x in self.nums[-k:]:
            p *= x
        return p
```

## Approach 1: Prefix products since the last zero
**Idea.** Running products restart at every zero; a suffix product is a quotient of two prefixes. Prefix sums are taught on Day 6.

**Why it works.** Invariant: `pre[i]` is the product of the first i numbers added after the most recent zero. If k is less than the number of such values, the last k all lie after that zero and their product is `pre[-1] / pre[-1 − k]` (exact, no zero involved). Otherwise the last k include the zero, so the product is 0 [Certain].

**Complexity.** Time O(1) per call (products stay within 32 bits by the guarantee), space O(n) [Certain].

```python
class ProductOfNumbers:
    def __init__(self):
        self.pre = [1]

    def add(self, num: int) -> None:
        if num == 0:
            self.pre = [1]
        else:
            self.pre.append(self.pre[-1] * num)

    def getProduct(self, k: int) -> int:
        if k >= len(self.pre):
            return 0
        return self.pre[-1] // self.pre[-1 - k]
```

## Interview choice
Approach 1 [Likely]. Lead with the zero problem: it is the whole question.
