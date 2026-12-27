# 2816. Double a Number Represented as a Linked List: solutions

[LeetCode 2816](https://leetcode.com/problems/double-a-number-represented-as-a-linked-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Convert to an integer, double, convert back.

**Complexity.** Time O(n^2) for the decimal conversions in CPython, space O(n) [Likely]. Worse, CPython 3.11+ refuses decimal conversions longer than 4300 digits unless `sys.set_int_max_str_digits` raises the limit: on 10^4 digits this raises `ValueError` (measured on 3.14) [Certain]. Whether LeetCode raises the limit is [Unclear]; the checker runs this only on short numbers.

```python
class Solution:
    def doubleIt(self, head: Optional[ListNode]) -> Optional[ListNode]:
        digits = []
        while head:
            digits.append(str(head.val))
            head = head.next
        s = str(int("".join(digits)) * 2)
        dummy = tail = ListNode()
        for ch in s:
            tail.next = ListNode(int(ch))
            tail = tail.next
        return dummy.next
```

## Approach 1: Reverse, double with carry, reverse back
**Idea.** Reverse the list so the least significant digit comes first, propagate the carry, append a final carry node, reverse again. Reversal is taught on Day 12.

**Why it works.** Standard column doubling from the least significant digit [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def doubleIt(self, head: Optional[ListNode]) -> Optional[ListNode]:
        def reverse(node):
            prev = None
            while node:
                node.next, prev, node = prev, node, node.next
            return prev

        head = reverse(head)
        node, carry, last = head, 0, None
        while node:
            carry, node.val = divmod(node.val * 2 + carry, 10)
            last, node = node, node.next
        if carry:
            last.next = ListNode(carry)
        return reverse(head)
```

## Approach 2: One forward pass with a one-digit lookahead
**Idea.** A digit gains a carry exactly when the next digit is at least 5; prepend a 1 if the head is at least 5.

**Why it works.** Doubling a digit gives at most 18, so the carry into the previous position is 1 exactly when the digit is at least 5, and a digit plus an incoming carry never produces a second carry (`2·9 mod 10 + 1 = 9`) [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def doubleIt(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if head.val >= 5:
            head = ListNode(0, head)
        node = head
        while node:
            node.val = node.val * 2 % 10 + (1 if node.next and node.next.val >= 5 else 0)
            node = node.next
        return head
```

## Interview choice
Approach 2 [Likely]; state why the carry is determined by the next digit alone.
