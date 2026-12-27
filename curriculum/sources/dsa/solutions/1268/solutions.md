# 1268. Search Suggestions System: solutions

[LeetCode 1268](https://leetcode.com/problems/search-suggestions-system/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each prefix, filter, sort, take 3.

**Complexity.** Time O(L·(n·L + n log n)), space O(n) [Certain].

```python
class Solution:
    def suggestedProducts(self, products: List[str], searchWord: str) -> List[List[str]]:
        out = []
        for k in range(1, len(searchWord) + 1):
            pre = searchWord[:k]
            out.append(sorted(p for p in products if p.startswith(pre))[:3])
        return out
```

## Approach 1: Sort once, binary search each prefix
**Idea.** Matching products are a contiguous sorted block; find its start with `bisect`. Taught on Days 10 and 13.

**Why it works.** In lexicographic order, all strings with prefix P lie between P and the first string greater than every P-prefixed string, so they are consecutive and start at `bisect_left(products, P)` [Certain].

**Complexity.** Time O(n log n · L + L·log n·L), space O(n) [Certain].

```python
from bisect import bisect_left

class Solution:
    def suggestedProducts(self, products: List[str], searchWord: str) -> List[List[str]]:
        products = sorted(products)
        out = []
        for k in range(1, len(searchWord) + 1):
            pre = searchWord[:k]
            i = bisect_left(products, pre)
            out.append([p for p in products[i:i + 3] if p.startswith(pre)])
        return out
```

## Approach 2: Two pointers narrowing the block
**Idea.** Keep `[lo, hi]` over the sorted products; for the k-th letter, advance lo past products whose k-th letter is too small (or missing) and retreat hi past those whose k-th letter is too large.

**Why it works.** Invariant: `products[lo..hi]` are exactly the products with the current prefix; each new letter can only shrink the block from both ends because the products are sorted [Certain].

**Complexity.** Time O(n log n · L + n + L), plus building the outputs; space O(n) [Certain].

```python
class Solution:
    def suggestedProducts(self, products: List[str], searchWord: str) -> List[List[str]]:
        products = sorted(products)
        lo, hi, out = 0, len(products) - 1, []
        for k, ch in enumerate(searchWord):
            while lo <= hi and (len(products[lo]) <= k or products[lo][k] < ch):
                lo += 1
            while lo <= hi and (len(products[hi]) <= k or products[hi][k] > ch):
                hi -= 1
            out.append(products[lo:min(lo + 3, hi + 1)])
        return out
```

## Approach 3: Trie storing the 3 best words at each node
**Idea.** Insert products in sorted order; each node keeps the first 3 words that pass through it. Walk the search word. Tries are taught on Day 26.

**Why it works.** Inserting in sorted order makes each node's list the 3 smallest words with that prefix [Certain].

**Complexity.** Time O(n log n · L + total length), space O(total length) [Certain].

```python
class Solution:
    def suggestedProducts(self, products: List[str], searchWord: str) -> List[List[str]]:
        root = {}
        for p in sorted(products):
            node = root
            for ch in p:
                node = node.setdefault(ch, {"#": []})
                if len(node["#"]) < 3:
                    node["#"].append(p)
        out, node = [], root
        for ch in searchWord:
            node = node.get(ch) if node is not None else None
            out.append(node["#"] if node else [])
        return out
```

## Interview choice
Approach 1 [Likely] for its brevity; Approach 3 is what interviewers usually expect when the topic is tries.
