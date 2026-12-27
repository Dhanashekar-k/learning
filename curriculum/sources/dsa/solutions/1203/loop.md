# 1203. Sort Items by Groups Respecting Dependencies: model 7-step loop

[LeetCode 1203](https://leetcode.com/problems/sort-items-by-groups-respecting-dependencies/) · Day 40, optional · Tools allowed: Days 1 to 40 (spanning trees, bridges and ordering, Day 40)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m ≤ n ≤ 3 · 10^4, total dependencies ≤ n [Likely].
- Two levels of topological sort: O(n + m + E) [Certain].

**Common wrong turn here:** one topological sort over items (it can split a group).

## 2. Contract
- **Input:** n, m, `group` (−1 = no group), `beforeItems`.
- **Output:** any order with dependencies respected and each group's items contiguous, or [] [Certain].
- **Edge cases the output must handle:**
  - a dependency cycle (inside or across groups);
  - all items ungrouped;
  - a cross-group edge forcing group order.

**Common wrong turn here:** giving all ungrouped items one shared group (they must not be forced together).

## 3. Brute force
Try every permutation and return the first valid one. Time O(n! · n), space O(n) [Certain].

**Common wrong turn here:** checking contiguity only for grouped items next to each other.

## 4. Target complexity
O(n + m + E) [Certain].

**Common wrong turn here:** nothing faster: every dependency is read.

## 5. Redundancy
> Permutations ignore the structure: contiguity means groups behave like super-nodes, so ordering groups by the cross-group edges and items inside each group by the inner edges solves both constraints.

**Common wrong turn here:** not naming the two-level sort.

## 6. Tool and invariant
> After giving each ungrouped item its own group, a cross-group edge a → b becomes group(a) → group(b) and an inner edge stays an item edge; a valid answer exists iff both levels are acyclic.

**Common wrong turn here:** putting every ungrouped item in group −1 together.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. New group ids for ungrouped items.
2. Topologically sort groups by cross edges and items within each group by inner edges.
3. Concatenate groups in order; [] on any cycle.

| Input | Expected | What it catches |
|---|---|---|
| `n = 8, m = 2, group = [-1, -1, 1, 0, 0, 1, 0, -1], beforeItems = [[], [6], [5], [6], [3, 6], [], [], []]` | `[6, 3, 4, 1, 5, 2, 0, 7]` | the ordinary case (any valid order) |
| `n = 8, m = 2, group = [-1, -1, 1, 0, 0, 1, 0, -1], beforeItems = [[], [6], [5], [6], [3], [], [4], []]` | `[]` | cycle inside a group |
| `n = 1, m = 1, group = [-1], beforeItems = [[]]` | `[0]` | one item |
| `n = 2, m = 1, group = [0, 0], beforeItems = [[1], []]` | `[1, 0]` | inner edge |

**Common wrong turn here:** no cycle test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the groups of the first test as boxes.
- **At step 5:** the real algorithmic difficulty. What do the boxes need among themselves?
- **At step 7:** an implementation problem. Give each ungrouped item its own group.
