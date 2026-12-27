# 234. Palindrome Linked List: solutions

[LeetCode 234](https://leetcode.com/problems/palindrome-linked-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Copy to a list.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def isPalindrome(self, head: Optional[ListNode]) -> bool:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next
        return vals == vals[::-1]
```

## Approach 1: Reverse the second half
**Idea.** Middle, reverse, compare. Linked lists are taught on Day 12.

**Why it works.** After the slow pointer stops at the middle, reversing from it yields the second half in reverse order; the list is a palindrome exactly when this reversed half matches the first half value by value [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def isPalindrome(self, head: Optional[ListNode]) -> bool:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        prev = None
        while slow:
            slow.next, prev, slow = prev, slow, slow.next
        a, b = head, prev
        while b:
            if a.val != b.val:
                return False
            a, b = a.next, b.next
        return True
```

## Interview choice
Approach 1 [Likely]; mention that it modifies the list unless you reverse back.
