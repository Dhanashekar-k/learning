# 169. Majority Element: solutions

[LeetCode 169](https://leetcode.com/problems/majority-element/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each element, count its copies; return the first whose count exceeds half.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        half = len(nums) // 2
        for x in nums:
            if sum(1 for y in nums if y == x) > half:
                return x
        return nums[0]
```

## Approach 1: Frequency dict with early return
**Idea.** Count as you go and return the first value whose count passes `n // 2`. Counting is taught on Day 3 (`dict` on Day 1).

**Why it works.** `count[x]` equals the copies of `x` among the elements read so far. A count above `n // 2` can belong only to the majority, because two different values cannot both have more than half of n elements [Certain].

**Complexity.** Time O(n), space O(d) for d distinct values [Certain].

```python
class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        half = len(nums) // 2
        count = {}
        for x in nums:
            count[x] = count.get(x, 0) + 1
            if count[x] > half:
                return x
        return nums[0]
```

## Approach 2: Sort and take the middle
**Idea.** After sorting, the element at index `n // 2` is the majority. Sorting is taught on Day 13 (Python's `sort` on Day 1).

**Why it works.** The majority occupies more than half the positions, so its contiguous run in sorted order must cover the middle index wherever the run starts [Certain].

**Complexity.** Time O(n log n), space O(n) for the sorted copy [Certain].

```python
class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        return sorted(nums)[len(nums) // 2]
```

## Approach 3: Boyer–Moore voting
**Idea.** Keep a candidate and a counter. A new element equal to the candidate adds one, a different one subtracts one; when the counter is zero, the next element becomes the candidate. Not taught in the plan's lessons; it is the standard answer to the "O(1) extra space" follow-up.

**Why it works.** Think of each decrement as cancelling one majority copy against one other element, or two non-majority elements against each other. Cancellation removes at most one majority copy per non-majority element, and there are fewer non-majority elements than majority copies, so the majority survives as the final candidate [Certain].

**Complexity.** Time O(n), space O(1) [Certain]. It needs the guarantee: without it you must verify the candidate with a second pass.

```python
class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        cand, cnt = None, 0
        for x in nums:
            if cnt == 0:
                cand = x
            cnt += 1 if x == cand else -1
        return cand
```

## Approach 4: Majority of each bit
**Idea.** For each of the 32 bits, the majority element's bit is whichever value (0 or 1) occurs in more than half the numbers at that position. Negative numbers are handled in 32-bit two's complement. Bits are taught on Day 36.

**Why it works.** At every bit position the majority element contributes more than n/2 copies of its own bit, so that bit value is in the majority at that position; assembling the 32 majority bits rebuilds the element [Certain].

**Complexity.** Time O(32·n), space O(1) [Certain].

```python
class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        half = len(nums) // 2
        res = 0
        for b in range(32):
            ones = sum((x >> b) & 1 for x in nums)
            if ones > half:
                res |= 1 << b
        return res - (1 << 32) if res >= 1 << 31 else res
```

## Interview choice
Start with Approach 1 (clear, linear) and expect the follow-up "can you do it in O(1) space?"; then give Approach 3 with the cancellation argument [Likely]. Approach 2 is the quickest to write if the interviewer only wants correctness. Approach 4 is worth mentioning to show you can reason per bit, but it is rarely what they want.
