# Pascal's Triangle III: solutions

[Pascal's Triangle III (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/pascals-triangle-iii?category=faqs-medium&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Build rows until row r.

**Complexity.** Time O(r^2), space O(r) [Certain].

```python
class Solution:
    def pascalTriangleIII(self, r: int, c: int) -> int:
        row = [1]
        for _ in range(r - 1):
            row = [1] + [row[i] + row[i + 1] for i in range(len(row) - 1)] + [1]
        return row[c - 1]
```

## Approach 1: Multiplicative binomial
**Idea.** C(n, k) by a running product.

**Why it works.** After step i the value is C(n, i + 1) = C(n, i) · (n − i) / (i + 1), and the product before division is divisible by i + 1 [Certain]. Using k ≤ n / 2 halves the work by symmetry.

**Complexity.** Time O(min(c, r − c)), space O(1) [Certain].

```python
class Solution:
    def pascalTriangleIII(self, r: int, c: int) -> int:
        n, k = r - 1, c - 1
        k = min(k, n - k)
        res = 1
        for i in range(k):
            res = res * (n - i) // (i + 1)
        return res
```

## Interview choice
Approach 1 [Likely].
