# Factorial of a Given Number: solutions

[Factorial of a Given Number (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/factorial-of-a-given-number-ii?category=basic-recursion&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Recompute each factorial recursively.

**Complexity.** Time O(K^2), space O(K) [Certain].

```python
class Solution:
    def factorialNumbers(self, n: int) -> List[int]:
        def fact(k):
            return 1 if k <= 1 else k * fact(k - 1)
        out, k = [], 1
        while fact(k) <= n:
            out.append(fact(k))
            k += 1
        return out
```

## Approach 1: Running product
**Idea.** Each factorial from the previous one.

**Why it works.** k! = (k − 1)! · k, and the sequence is increasing, so the loop stops at the first factorial above n [Certain].

**Complexity.** Time O(K), space O(K) [Certain].

```python
class Solution:
    def factorialNumbers(self, n: int) -> List[int]:
        out, fact, k = [], 1, 1
        while fact <= n:
            out.append(fact)
            k += 1
            fact *= k
        return out
```

## Interview choice
Approach 1 [Likely].
