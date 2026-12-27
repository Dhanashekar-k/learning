# 66. Plus One: solutions

[LeetCode 66](https://leetcode.com/problems/plus-one/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Convert to an integer, add one, convert back.

**Complexity.** Time O(n), space O(n) [Certain]. Correct in Python only because its integers are unbounded.

```python
class Solution:
    def plusOne(self, digits: List[int]) -> List[int]:
        value = int("".join(map(str, digits))) + 1
        return [int(c) for c in str(value)]
```

## Approach 1: Carry from the right
**Idea.** Turn trailing 9s into 0s; increment the first digit below 9; if every digit was 9, prepend a 1. Array simulation is in the Day 7 coverage lesson.

**Why it works.** Adding one to a number ending in m nines turns those nines into zeros and adds one to the digit before them; if there is no such digit, the result is 1 followed by n zeros [Certain].

**Complexity.** Time O(n) worst case (all 9s), O(1) when the last digit is below 9; space O(1) extra, or O(n) when a digit is prepended [Certain].

```python
class Solution:
    def plusOne(self, digits: List[int]) -> List[int]:
        digits = digits[:]
        for i in range(len(digits) - 1, -1, -1):
            if digits[i] < 9:
                digits[i] += 1
                return digits
            digits[i] = 0
        return [1] + digits
```

## Interview choice
Approach 1 [Likely]. Mention that the all-9s case is the only one that grows the list, and that the same carry loop generalises to adding two digit arrays (LeetCode 989) or two linked-list numbers (LeetCode 2, Day 12).
