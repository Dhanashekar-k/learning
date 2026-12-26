# Coverage lesson: doubly linked lists and building lists by hand

*New (Dec 2026). Covers Striver A2Z step 7, "Fundamentals" (singly and doubly linked lists) and the doubly linked FAQs. Attempt each "Before you read" box first.*

Most linked-list bugs come from treating the head, the tail and the middle as different cases. Sentinel (dummy) nodes remove the difference.

## 1. Singly linked: insert and delete anywhere with one dummy

> **Before you read.** Write `delete_kth(head, k)` (1-based) and `insert_at(head, k, x)` so that k = 1 needs no special case.

**Invariant:** `prev` is the node *before* the position you are working on. With a dummy in front of the head, every real position has a node before it.

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next

def delete_kth(head, k):
    dummy = ListNode(0, head)
    prev = dummy
    for _ in range(k - 1):
        if prev.next is None:
            return dummy.next             # fewer than k nodes: nothing to delete
        prev = prev.next
    if prev.next is not None:
        prev.next = prev.next.next
    return dummy.next

def insert_at(head, k, x):                # new node becomes position k (1-based)
    dummy = ListNode(0, head)
    prev = dummy
    for _ in range(k - 1):
        if prev.next is None:
            break                         # past the end: append
        prev = prev.next
    prev.next = ListNode(x, prev.next)
    return dummy.next
```

Deleting the node with value X, inserting before value X, deleting the tail: the same loop with a different stopping condition. Always return `dummy.next`, because the head may have changed.

## 2. Doubly linked with two sentinels

> **Before you read.** With nodes that have `prev` and `next`, how many pointers change when you insert a node between a and b? When you remove a node?

Insert between a and b: four pointers (`node.prev`, `node.next`, `a.next`, `b.prev`). Remove x: two (`x.prev.next`, `x.next.prev`). With a `head` sentinel and a `tail` sentinel that are never removed, every real node has both neighbours, so neither operation needs an `if`.

```python
class DNode:
    __slots__ = ("val", "prev", "next")
    def __init__(self, val=None):
        self.val, self.prev, self.next = val, None, None

class DList:
    def __init__(self):
        self.head, self.tail = DNode(), DNode()      # sentinels
        self.head.next, self.tail.prev = self.tail, self.head
    def insert_after(self, a, x):
        b, node = a.next, DNode(x)
        node.prev, node.next = a, b
        a.next = b.prev = node
        return node
    def remove(self, node):
        node.prev.next, node.next.prev = node.next, node.prev
    def push_front(self, x):
        return self.insert_after(self.head, x)
    def push_back(self, x):
        return self.insert_after(self.tail.prev, x)
    def values(self):
        out, cur = [], self.head.next
        while cur is not self.tail:
            out.append(cur.val); cur = cur.next
        return out

def from_array(arr):
    d = DList()
    for x in arr:
        d.push_back(x)
    return d
```

This is the structure inside an LRU cache (Day 26): a hash map from key to node gives O(1) access, and the list gives O(1) "move to front" and "remove the oldest".

## 3. Reversing a doubly linked list

Swap `prev` and `next` in every node; the old tail becomes the head. Without sentinels:

```python
def reverse_dll(head):
    cur, new_head = head, None
    while cur:
        cur.prev, cur.next = cur.next, cur.prev
        new_head = cur
        cur = cur.prev                    # the old next
    return new_head
```

## 4. Doubly linked FAQs in Striver's sheet

- **Delete all occurrences of a key:** walk once; for each match, relink its neighbours (two pointers), taking care when the match is the head.
- **Remove duplicates from a sorted DLL:** for each node, skip forward while the next value is equal, then link the node to the first different one, and that one's `prev` back.
- **Pairs with a given sum in a sorted DLL:** two pointers from the head and the tail moving inward, exactly like two pointers on a sorted array, stopping when they meet or cross. O(n), O(1).

## Traps

- Updating `a.next` before reading `a.next` into `b`: you lose the rest of the list. Read every pointer you will need first.
- Forgetting the `prev` pointers when relinking in a DLL: `next` traversal still works, so the bug hides until something walks backwards.
- Returning the old `head` after an operation that could delete or replace it.

## Practice

Today's Striver A2Z bank (deletion and insertion at head, tail and position k; array to DLL; DLL deletions and insertions; DLL FAQs). Do them from a blank editor with one dummy (singly) or two sentinels (doubly), and write the invariant for `prev` before coding.
