# Count of odd numbers in Array: solutions

[Count of odd numbers in Array (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/count-of-odd-numbers-in-array?category=basic-arrays&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Filter and count.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def countOdd(self, arr: List[int]) -> int:
        return len([x for x in arr if x % 2 == 1])
```

## Approach 1: Counter in one pass
**Idea.** Increment on each odd element.

**Why it works.** Python's % returns a result with the sign of the divisor, so x % 2 is 1 exactly for odd x [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def countOdd(self, arr: List[int]) -> int:
        count = 0
        for x in arr:
            if x % 2 == 1:
                count += 1
        return count
```

## Interview choice
Approach 1 [Likely].
