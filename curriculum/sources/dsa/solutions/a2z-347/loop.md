# Convert Array to Doubly Linked List: model 7-step loop

[Convert Array to Doubly Linked List (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/create-a-doubly-linked-list-from-a-given-array/1) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `convertArr2DLL(self, arr)` returning the head. Nodes are `Node(data, next, prev)`; the site's class may differ in names [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- One pass [Certain].

**Common wrong turn here:** forgetting to set prev pointers.

## 2. Contract
- **Input:** `arr`.
- **Output:** the head of a doubly linked list holding arr in order [Certain].
- **Edge cases the output must handle:**
  - one element;
  - two elements;
  - long array.

**Common wrong turn here:** linking next pointers only.

## 3. Brute force
Create all nodes first, then link each pair in a second pass. Time O(n), space O(n) [Certain].

**Common wrong turn here:** linking i to i + 1 but not i + 1 back to i.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> The two-pass version keeps a separate list of nodes only to link neighbours, though each new node can be linked to the previous one as soon as it is created.

**Common wrong turn here:** not naming the running tail.

## 6. Tool and invariant
> After processing k values, tail is the k-th node and the list head..tail is a correct doubly linked list of them.

**Common wrong turn here:** creating the node without prev = tail.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. head = tail = None.
2. For each value: node.prev = tail; tail.next = node; tail = node.
3. Return head.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [1, 2, 3]` | `[1, 2, 3]` | the ordinary case |
| `arr = [7]` | `[7]` | one element |
| `arr = [4, 4]` | `[4, 4]` | duplicates |
| `arr = [9, 8, 7, 6]` | `[9, 8, 7, 6]` | longer |

**Common wrong turn here:** no test that changes the head or the tail.

## If you got stuck
- **At step 3:** a comprehension gap. Draw both arrows between each pair.
- **At step 5:** the real algorithmic difficulty. What does the running tail let you do?
- **At step 7:** an implementation problem. Set prev when you create the node.
