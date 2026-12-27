# Sum of Array Elements II: solutions

[Sum of Array Elements II (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/sum-of-array-elements-ii?category=basic-recursion&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Recursion on slices.

**Complexity.** Time O(n^2), space O(n^2) total [Certain].

```python
class Solution:
    def arraySum(self, nums: List[int]) -> int:
        return 0 if not nums else nums[0] + self.arraySum(nums[1:])
```

## Approach 1: Recursion with an index
**Idea.** Same recursion, no copies. Taught on Day 15.

**Why it works.** go(i) sums nums[i:] by induction from the end [Certain].

**Complexity.** Time O(n), space O(n) stack [Certain].

```python
class Solution:
    def arraySum(self, nums: List[int]) -> int:
        def go(i):
            return 0 if i == len(nums) else nums[i] + go(i + 1)
        return go(0)
```

## Interview choice
Approach 1 when recursion is the point; otherwise sum(nums) [Likely].
