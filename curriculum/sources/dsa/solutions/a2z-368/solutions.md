# Count number of odd digits in a number: solutions

[Count number of odd digits in a number (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/count-number-of-odd-digits-in-a-number?category=basic-maths&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Count odd characters in the decimal string.

**Complexity.** Time O(d), space O(d) [Certain].

```python
class Solution:
    def countOddDigit(self, n: int) -> int:
        return sum(1 for ch in str(n) if ch in "13579")
```

## Approach 1: Digit loop
**Idea.** Read digits with % 10 and drop them with // 10.

**Why it works.** The last decimal digit of n is n % 10, and n // 10 removes it, so every digit is tested once [Certain].

**Complexity.** Time O(d), space O(1) [Certain].

```python
class Solution:
    def countOddDigit(self, n: int) -> int:
        count = 0
        while n > 0:
            if n % 10 % 2 == 1:
                count += 1
            n //= 10
        return count
```

## Interview choice
Approach 1 [Likely].
