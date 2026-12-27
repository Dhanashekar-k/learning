# 133. Clone Graph: model 7-step loop

[LeetCode 133](https://leetcode.com/problems/clone-graph/) · Day 24, core · Tools allowed: Days 1 to 24 (graph traversal with a visited map, Days 22 to 24).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 100 nodes with unique values 1..n; the graph is undirected and connected; the input is node 1 or None [Likely].
- Size is tiny; the difficulty is cycles: without a map from original to copy, the traversal never ends [Certain].

**Common wrong turn here:** recursing into neighbours without remembering which nodes are already copied.

## 2. Contract
- **Input:** a reference to one node (or None).
- **Output:** a reference to the corresponding node of a deep copy: new node objects, same values, same neighbour lists (in the same order) [Certain].
- **Edge cases the output must handle:**
  - empty graph (None);
  - a single node with no neighbours;
  - cycles.

**Common wrong turn here:** reusing an original node inside the copy.

## 3. Brute force
Two passes: traverse the original to collect all nodes by value, create one copy per value, then fill each copy's neighbour list from the original's. Time O(V + E), space O(V) — already linear, just two passes [Certain].

**Common wrong turn here:** creating a new copy every time a node is seen as a neighbour.

## 4. Target complexity
O(V + E) in one traversal [Certain].

**Common wrong turn here:** worrying about speed; correctness on cycles is the point.

## 5. Redundancy
> The two-pass version traverses the graph twice, though a map from original node to copy lets one traversal create each copy when first seen and wire each edge as it is explored.

**Common wrong turn here:** "two passes is slow" when the real point is the original-to-copy map.

## 6. Tool and invariant
> Traverse with a stack and a map `copy[original]`: a node gets its copy when first discovered, and when a node is processed every neighbour's copy (created if missing) is appended to its copy's list, so each edge is wired exactly once per direction.

**Common wrong turn here:** appending neighbours when a node is discovered instead of when it is processed, which can wire edges twice.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If node is None, return None; `copy = {node: Node(node.val)}`; stack = [node].
2. Pop x; for each neighbour y: if y not in copy, create it and push y; append `copy[y]` to `copy[x].neighbors`.
3. Return `copy[node]`.

| Input | Expected | What it catches |
|---|---|---|
| `adjList = [[2, 4], [1, 3], [2, 4], [1, 3]]` | `[[2, 4], [1, 3], [2, 4], [1, 3]]` | a 4-cycle |
| `adjList = [[]]` | `[[]]` | one isolated node |
| `adjList = []` | `[]` | empty graph |
| `adjList = [[2], [1]]` | `[[2], [1]]` | two nodes |
| `adjList = [[2, 3], [1, 3], [1, 2]]` | `[[2, 3], [1, 3], [1, 2]]` | a triangle |

**Common wrong turn here:** the checker also verifies that no original node appears in the copy.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test and copy it by hand, noting when you revisit a node.
- **At step 5:** the real algorithmic difficulty here is small: a dictionary from original to copy doubles as the visited set.
- **At step 7:** an implementation problem. Create a copy on discovery, wire edges on processing.
