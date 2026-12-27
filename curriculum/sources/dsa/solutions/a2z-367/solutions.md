# Count all Digits of a Number: solutions

[Count all Digits of a Number (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/count-total-digits-in-a-number/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Length of the decimal string.

**Complexity.** Time O(d), space O(d) [Certain].

```python
class Solution:
    def countDigits(self, n: int) -> int:
        return len(str(n))
```

## Approach 1: Repeated division by 10
**Idea.** Strip one digit per step.

**Why it works.** n // 10 removes exactly the last decimal digit of a positive n, so the loop runs once per digit [Certain].

**Complexity.** Time O(d), space O(1) [Certain].

```python
class Solution:
    def countDigits(self, n: int) -> int:
        if n == 0:
            return 1
        count = 0
        while n > 0:
            n //= 10
            count += 1
        return count
```

## Interview choice
Either; Approach 1 shows the digit loop that the next few problems reuse [Likely].
