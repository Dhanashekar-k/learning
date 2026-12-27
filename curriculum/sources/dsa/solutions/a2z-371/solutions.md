# Factorial of a given number: solutions

[Factorial of a given number (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/factorial-of-a-given-number-i?category=basic-maths&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Direct recursion.

**Complexity.** Time O(n), space O(n) stack [Certain].

```python
class Solution:
    def factorial(self, n: int) -> int:
        return 1 if n <= 1 else n * self.factorial(n - 1)
```

## Approach 1: Iterative product
**Idea.** Multiply 2, 3, …, n into an accumulator.

**Why it works.** By induction prod equals k! after step k, and the empty product (n = 0 or 1) is 1 [Certain].

**Complexity.** Time O(n) multiplications, space O(1) besides the result [Certain].

```python
class Solution:
    def factorial(self, n: int) -> int:
        prod = 1
        for k in range(2, n + 1):
            prod *= k
        return prod
```

## Interview choice
Approach 1 [Likely]; mention `math.factorial` and overflow in fixed-width languages.
