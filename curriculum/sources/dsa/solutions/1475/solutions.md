# 1475. Final Prices With a Special Discount in a Shop: solutions

[LeetCode 1475](https://leetcode.com/problems/final-prices-with-a-special-discount-in-a-shop/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Scan right for each item.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def finalPrices(self, prices: List[int]) -> List[int]:
        out = []
        for i, p in enumerate(prices):
            d = next((q for q in prices[i + 1:] if q <= p), 0)
            out.append(p - d)
        return out
```

## Approach 1: Monotonic stack of waiting items
**Idea.** Pop items whose discount just arrived. Taught on Day 9.

**Why it works.** An index stays on the stack until the first later price ≤ its own arrives; the stack is non-decreasing, so all items that this price discounts are on top and are popped together [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def finalPrices(self, prices: List[int]) -> List[int]:
        ans = prices[:]
        st = []
        for j, p in enumerate(prices):
            while st and prices[st[-1]] >= p:
                ans[st.pop()] -= p
            st.append(j)
        return ans
```

## Interview choice
Approach 1 [Likely]; it is the 'next smaller or equal element' pattern.
