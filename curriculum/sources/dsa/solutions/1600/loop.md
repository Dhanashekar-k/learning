# 1600. Throne Inheritance: model 7-step loop

[LeetCode 1600](https://leetcode.com/problems/throne-inheritance/) · Day 50 (repair) · Tools allowed: Days 1 to 50 (pre-order DFS on an n-ary tree, Day 16; design, Day 45).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 births and deaths; at most 10 calls to getInheritanceOrder; names distinct [Likely].
- Each order query can afford O(n); births and deaths should be O(1) [Certain].

**Common wrong turn here:** removing dead people from the tree, which loses their children's position.

## 2. Contract
- **Input:** `ThroneInheritance(kingName)`, then `birth(parent, child)`, `death(name)`, `getInheritanceOrder()`.
- **Output:** the current order of succession: a pre-order walk of the family tree (children in birth order), skipping dead people [Certain].
- **Edge cases the output must handle:**
  - the king dying (still the root of the walk, just skipped);
  - a dead parent with living children;
  - many generations (deep tree).

**Common wrong turn here:** recursion on a 10^5-deep family line.

## 3. Brute force
Simulate the successor rule literally: start from the king and repeatedly find the next heir by scanning the visited set and children lists. Time O(n^2) per order query, space O(n) [Certain].

**Common wrong turn here:** treating birth order across different parents as relevant.

## 4. Target complexity
O(1) per birth and death, O(n) per order query [Certain].

**Common wrong turn here:** rebuilding the order after every birth.

## 5. Redundancy
> Re-deriving each next heir by scanning repeats work, though the successor rule is exactly a pre-order traversal of the family tree with children in birth order, so one traversal produces the whole order.

**Common wrong turn here:** missing that the successor rule is pre-order.

## 6. Tool and invariant
> Keep `children[name]` lists in birth order and a `dead` set; the order is an iterative pre-order DFS from the king that outputs only living names.

**Common wrong turn here:** pushing children onto the stack in birth order, which visits them reversed.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. children dict, dead set.
2. birth appends; death adds to the set.
3. Iterative DFS pushing children in reverse.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["ThroneInheritance", "birth", "birth", "birth", "birth", "birth", "birth", "getInheritanceOrder", "death", "getInheritanceOrder"], args = [["king"], ["king", "andy"], ["king", "bob"], ["king", "catherine"], ["andy", "matthew"], ["bob", "alex"], ["bob", "asha"], [], ["bob"], []]` | `[None, None, None, None, None, None, None, ["king", "andy", "matthew", "bob", "alex", "asha", "catherine"], None, ["king", "andy", "matthew", "alex", "asha", "catherine"]]` | the ordinary case |
| `ops = ["ThroneInheritance", "getInheritanceOrder"], args = [["k"], []]` | `[None, ["k"]]` | only the king |
| `ops = ["ThroneInheritance", "birth", "death", "getInheritanceOrder"], args = [["k"], ["k", "a"], ["k"], []]` | `[None, None, None, ["a"]]` | the king dies |
| `ops = ["ThroneInheritance", "birth", "birth", "death", "getInheritanceOrder"], args = [["k"], ["k", "a"], ["a", "b"], ["a"], []]` | `[None, None, None, None, ["k", "b"]]` | dead parent, living child |
| `ops = ["ThroneInheritance", "birth", "birth", "birth", "getInheritanceOrder"], args = [["k"], ["k", "a"], ["a", "b"], ["k", "c"], []]` | `[None, None, None, None, ["k", "a", "b", "c"]]` | grandchild before uncle |

**Common wrong turn here:** no dead-parent test.

## If you got stuck
- **At step 3:** a comprehension gap. Derive the first order by hand from the successor rule.
- **At step 5:** the real algorithmic difficulty. Recognise the rule as pre-order.
- **At step 7:** an implementation problem. Push children reversed; skip the dead on output only.
