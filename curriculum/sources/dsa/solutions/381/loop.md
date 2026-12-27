# 381. Insert Delete GetRandom O(1) - Duplicates allowed: model 7-step loop

[LeetCode 381](https://leetcode.com/problems/insert-delete-getrandom-o1-duplicates-allowed/) · Day 45, optional · Tools allowed: Days 1 to 45 (design: composing structures, Day 45)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Values in 32-bit range, up to 2 · 10^5 calls; getRandom only on a non-empty collection [Likely].
- List plus value → set of indices: O(1) average per call [Certain].

**Common wrong turn here:** one index per value (duplicates need a set of indices).

## 2. Contract
- **Input:** RandomizedCollection(); insert(val), remove(val), getRandom().
- **Output:** insert: True if val was absent; remove: True if val was present (removes one copy); getRandom: a random element with probability proportional to its count [Certain].
- **Edge cases the output must handle:**
  - removing a value that is the last list element;
  - removing one copy of a duplicate;
  - remove from empty.

**Common wrong turn here:** making getRandom uniform over distinct values.

## 3. Brute force
A plain list: membership by scanning, list.remove, random.choice. Time O(n) insert and remove, O(1) getRandom, space O(n) [Certain].

**Common wrong turn here:** returning True from insert for every call.

## 4. Target complexity
O(1) average per operation [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Scanning the list to find a copy is linear, though a dictionary from value to the set of its indices finds one at once, and swapping it with the last element makes removal O(1).

**Common wrong turn here:** not naming swap-with-last.

## 6. Tool and invariant
> vals is the multiset as a list; pos[v] is exactly the set of indices holding v; removal moves the last element into the freed slot and updates both index sets.

**Common wrong turn here:** the case where the removed index is the last index (update in the right order).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. insert: append, add the index, return whether it is the only one.
2. remove: pop an index i of val; move last into i; fix pos[last]; pop the list.
3. getRandom: random.choice(vals).

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["RandomizedCollection", "insert", "insert", "insert", "remove", "remove", "remove"], args = [[], [1], [1], [2], [1], [1], [1]]` | `[None, True, False, True, True, True, False]` | duplicates |
| `ops = ["RandomizedCollection", "remove"], args = [[], [5]]` | `[None, False]` | remove from empty |
| `ops = ["RandomizedCollection", "insert", "remove", "insert"], args = [[], [3], [3], [3]]` | `[None, True, True, True]` | re-insert after removal |
| `ops = ["RandomizedCollection", "insert", "insert", "remove", "insert"], args = [[], [4], [5], [4], [5]]` | `[None, True, True, True, False]` | swap with last |

**Common wrong turn here:** no swap-with-last test.

## If you got stuck
- **At step 3:** a comprehension gap. Track vals and pos through the last test.
- **At step 5:** the real algorithmic difficulty. How do you delete from the middle of a list in O(1)?
- **At step 7:** an implementation problem. Handle i equal to the last index.
