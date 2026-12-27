# 380. Insert Delete GetRandom O(1): model 7-step loop

[LeetCode 380](https://leetcode.com/problems/insert-delete-getrandom-o1/) · Day 26, core · Tools allowed: Days 1 to 26 (hash maps, Day 3; array tricks, Day 2; design practice, Day 26).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Values are 32-bit integers; up to 2·10^5 calls; `getRandom` is only called on a non-empty set and must return each element with equal probability; every operation O(1) average [Likely].
- A set gives O(1) insert and remove but no O(1) uniform random pick; a list gives the pick but O(n) removal [Certain].

**Common wrong turn here:** `random.choice(list(the_set))`, which is O(n) per call.

## 2. Contract
- **Input:** `insert(val)`, `remove(val)`, `getRandom()` on `RandomizedSet()`.
- **Output:** `insert` returns True if val was absent (and adds it); `remove` returns True if val was present (and removes it); `getRandom` returns a uniformly random current element [Certain].
- **Edge cases the output must handle:**
  - removing the last element in the array;
  - inserting a duplicate (False);
  - removing an absent value (False).

**Common wrong turn here:** removing from the middle of the list by `list.remove`, which is O(n).

## 3. Brute force
Keep a plain list: membership by scanning, removal by `list.remove`, random pick by `random.choice`. Time O(n) for insert and remove, O(1) for getRandom; space O(n) [Certain].

**Common wrong turn here:** keeping only a set and converting it on each `getRandom`.

## 4. Target complexity
O(1) average per operation [Certain].

**Common wrong turn here:** a balanced tree (O(log n)), more than needed.

## 5. Redundancy
> The list scan searches for an element whose position a hash map could store, and removing from the middle shifts elements that could stay put if the last element filled the hole.

**Common wrong turn here:** naming only the map and not the swap-with-last trick.

## 6. Tool and invariant
> An array of values plus a map from value to its index; to remove, move the last value into the removed slot (updating its index) and pop the end; the array always holds exactly the current set, so `random.choice` on it is uniform.

**Common wrong turn here:** updating the moved element's index after deleting the removed value's entry when they are the same value (the last element), which re-inserts it.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `insert`: if present return False; append and record the index.
2. `remove`: if absent return False; `i = pos[val]`, `last = arr[-1]`; `arr[i] = last`, `pos[last] = i`; pop the end; delete `pos[val]`.
3. `getRandom`: `random.choice(arr)`.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["RandomizedSet", "insert", "remove", "insert", "getRandom", "remove", "insert", "getRandom"], args = [[], [1], [2], [2], [], [1], [2], []]` | `[None, True, False, True, 1, True, False, 2]` | the ordinary case (the first random pick may be 1 or 2) |
| `ops = ["RandomizedSet", "insert", "insert", "remove", "remove"], args = [[], [5], [5], [5], [5]]` | `[None, True, False, True, False]` | duplicates and double removal |
| `ops = ["RandomizedSet", "insert", "getRandom"], args = [[], [-7], []]` | `[None, True, -7]` | one element |
| `ops = ["RandomizedSet", "remove"], args = [[], [0]]` | `[None, False]` | removing from empty |
| `ops = ["RandomizedSet", "insert", "insert", "remove", "getRandom"], args = [[], [1], [2], [1], []]` | `[None, True, True, True, 2]` | removing a non-last element |

**Common wrong turn here:** the checker accepts any current element for `getRandom` and separately tests uniformity.

## If you got stuck
- **At step 3:** a comprehension gap. Track the array and map through the first test.
- **At step 5:** the real algorithmic difficulty. Array for random access, map for positions, swap-with-last for O(1) removal.
- **At step 7:** an implementation problem. Delete the removed value's map entry last.
