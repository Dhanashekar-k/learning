# Sum of Digits in a Given Number: solutions

[Sum of Digits (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/sum-of-digits1742/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Recursion on n // 10.

**Complexity.** Time O(d), space O(d) stack [Certain].

```python
class Solution:
    def sumOfDigits(self, n: int) -> int:
        return 0 if n == 0 else n % 10 + self.sumOfDigits(n // 10)
```

## Approach 1: Digit loop
**Idea.** Strip digits and add them.

**Why it works.** Each step moves the last digit into the total and removes it from n [Certain].

**Complexity.** Time O(d), space O(1) [Certain].

```python
class Solution:
    def sumOfDigits(self, n: int) -> int:
        total = 0
        while n:
            total += n % 10
            n //= 10
        return total
```

## Interview choice
Approach 1 [Likely].
