# 283. Move Zeroes: solutions

[LeetCode 283](https://leetcode.com/problems/move-zeroes/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Whenever a zero is found, shift the rest of the list left by one and put the zero at the end; do not advance past the position just filled.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def moveZeroes(self, nums: List[int]) -> None:
        n = len(nums)
        end = n                       # nums[end:] are zeros already moved
        i = 0
        while i < end:
            if nums[i] == 0:
                for j in range(i, n - 1):
                    nums[j] = nums[j + 1]
                nums[n - 1] = 0
                end -= 1
            else:
                i += 1
```

## Approach 1: Copy non-zeros forward, then fill zeros
**Idea.** A write pointer collects non-zeros in order at the front; the tail is set to zero afterwards. Read and write pointers are taught on Day 4.

**Why it works.** Invariant: after reading `nums[:read]`, `nums[:write]` holds exactly its non-zero elements in order, and `write ≤ read`, so writing never overwrites an unread element. At the end the positions from `write` on must all be zeros [Certain].

**Complexity.** Time O(n), space O(1); exactly n writes [Certain].

```python
class Solution:
    def moveZeroes(self, nums: List[int]) -> None:
        write = 0
        for x in nums:
            if x != 0:
                nums[write] = x
                write += 1
        for i in range(write, len(nums)):
            nums[i] = 0
```

## Approach 2: Swap non-zeros into place
**Idea.** Same write pointer, but swap instead of copy, so the zeros are carried into the tail automatically.

**Why it works.** Invariant: `nums[:write]` are the non-zeros read so far, in order, and `nums[write:read]` are all zeros. Swapping a non-zero at `read` with the zero (or itself) at `write` extends both regions correctly [Certain].

**Complexity.** Time O(n), space O(1); the number of writes is 2 × (non-zeros that move), which is fewer than Approach 1 when there are few zeros [Certain].

```python
class Solution:
    def moveZeroes(self, nums: List[int]) -> None:
        write = 0
        for read in range(len(nums)):
            if nums[read] != 0:
                if read != write:
                    nums[write], nums[read] = nums[read], nums[write]
                write += 1
```

## Interview choice
Approach 2 [Likely]: one pass, and the follow-up "minimise the number of operations" is answered by the `read != write` check. State the two-region invariant (`[0, write)` non-zeros, `[write, read)` zeros) before writing the loop.
