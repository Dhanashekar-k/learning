# 2. Add Two Numbers: solutions

[LeetCode 2](https://leetcode.com/problems/add-two-numbers/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Convert to Python integers, add, convert back.

**Complexity.** Time O(n + m), space O(n + m) [Certain]. Correct only because Python integers are unbounded.

```python
class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        def to_int(node):
            v, p = 0, 1
            while node:
                v += node.val * p
                p *= 10
                node = node.next
            return v

        s = to_int(l1) + to_int(l2)
        dummy = tail = ListNode()
        while True:
            s, d = divmod(s, 10)
            tail.next = ListNode(d)
            tail = tail.next
            if s == 0:
                return dummy.next
```

## Approach 1: Column addition with a carry
**Idea.** Add digit by digit from the least significant end, carrying into the next position. Lists are taught on Day 12.

**Why it works.** Invariant: after k steps the output holds the k lowest digits of the sum and `carry` is the overflow into position k. The loop runs until both lists are exhausted and no carry remains, so every digit of the sum is produced [Certain].

**Complexity.** Time O(max(n, m)), space O(1) extra besides the output [Certain].

```python
class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = tail = ListNode()
        carry = 0
        while l1 or l2 or carry:
            total = carry
            if l1:
                total += l1.val
                l1 = l1.next
            if l2:
                total += l2.val
                l2 = l2.next
            carry, d = divmod(total, 10)
            tail.next = ListNode(d)
            tail = tail.next
        return dummy.next
```

## Approach 2: Recursive
**Idea.** The sum list's head is `(a + b + carry) % 10`, followed by the sum of the tails with the new carry. Recursion is taught on Day 15.

**Why it works.** Same column addition, one position per call; the base case returns `None` when both lists and the carry are exhausted [Certain].

**Complexity.** Time O(max(n, m)), space O(max(n, m)) call stack, at most about 101 frames [Certain].

```python
class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        def add(a, b, carry):
            if not a and not b and not carry:
                return None
            total = carry + (a.val if a else 0) + (b.val if b else 0)
            return ListNode(total % 10, add(a.next if a else None, b.next if b else None, total // 10))

        return add(l1, l2, 0)
```

## Interview choice
Approach 1 [Likely]. The follow-up is usually "digits stored most significant first" (LeetCode 445): reverse both lists or use stacks, then add as here.
