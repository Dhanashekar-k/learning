# Convert Array to Doubly Linked List: solutions

[Convert Array to Doubly Linked List (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/create-a-doubly-linked-list-from-a-given-array/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker builds doubly linked lists, verifies every prev link of the result, and compares the values.

## Brute force
**Idea.** Read the values into a Python list, edit it, and build a fresh doubly linked list.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def convertArr2DLL(self, arr: List[int]) -> "Node":
        nodes = [Node(v) for v in arr]
        for a, b in zip(nodes, nodes[1:]):
            a.next, b.prev = b, a
        return nodes[0]
```

## Approach 1: Append with a running tail
**Idea.** One pass. Taught on Day 12.

**Why it works.** Each new node is linked both ways to the current tail, so the invariant holds after every step [Certain].

**Complexity.** Time O(n), space O(1) besides the nodes [Certain].

```python
class Solution:
    def convertArr2DLL(self, arr: List[int]) -> "Node":
        head = tail = None
        for v in arr:
            node = Node(v, None, tail)
            if tail:
                tail.next = node
            else:
                head = node
            tail = node
        return head
```

## Interview choice
Approach 1 [Likely]; update both next and prev on every relink.
