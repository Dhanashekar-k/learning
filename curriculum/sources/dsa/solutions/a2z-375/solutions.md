# Return the Largest Digit in a Number: solutions

[Return the Largest Digit in a Number (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/return-the-largest-digit-in-a-number?category=basic-maths&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Largest character of the decimal string.

**Complexity.** Time O(d), space O(d) [Certain].

```python
class Solution:
    def largestDigit(self, n: int) -> int:
        return int(max(str(n)))
```

## Approach 1: Digit loop with a running maximum
**Idea.** Read each digit and keep the largest.

**Why it works.** Every digit is read once by % 10 before // 10 drops it, so best is the maximum digit [Certain].

**Complexity.** Time O(d), space O(1) [Certain].

```python
class Solution:
    def largestDigit(self, n: int) -> int:
        best = 0
        while n > 0:
            best = max(best, n % 10)
            if best == 9:
                break
            n //= 10
        return best
```

## Interview choice
Approach 1 [Likely].
