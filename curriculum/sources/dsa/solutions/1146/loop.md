# 1146. Snapshot Array: model 7-step loop

[LeetCode 1146](https://leetcode.com/problems/snapshot-array/) · Day 45 · Tools allowed: Days 1 to 45 (per-key version lists with binary search, Days 10 and 45).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ length ≤ 5·10^4; up to 5·10^4 calls; values up to 10^9 [Likely].
- Copying the array on every snap is O(length) per snap and up to 2.5·10^9 stored values: too much. Recording only changes is O(1) per set and O(log) per get [Certain].

**Common wrong turn here:** storing a full copy per snapshot.

## 2. Contract
- **Input:** `SnapshotArray(length)`, then `set(index, val)`, `snap()`, `get(index, snap_id)`.
- **Output:** `snap` returns the id of the snapshot just taken (0, 1, …); `get` returns the value index had when snapshot snap_id was taken; initial values are 0 [Certain].
- **Edge cases the output must handle:**
  - several sets to one index between snaps (only the last counts);
  - get for an index never set (0);
  - snaps with no changes.

**Common wrong turn here:** returning the next snap id instead of the one just taken.

## 3. Brute force
Keep the current array and append a full copy on each snap. Time O(length) per snap, O(1) per get, space O(length · snaps) [Certain].

**Common wrong turn here:** copying by reference.

## 4. Target complexity
O(1) set, O(1) snap, O(log s) get [Certain].

**Common wrong turn here:** scanning an index's history linearly.

## 5. Redundancy
> Copying the whole array stores values that did not change, though each index needs only the list of (snap id, value) pairs at which it changed, and get finds the last change at or before snap_id by binary search.

**Common wrong turn here:** "copies are big" without per-index histories.

## 6. Tool and invariant
> `hist[i]` = list of (snap_id, value) with strictly increasing snap ids, starting with (0, 0); set overwrites the last entry if it has the current snap id, else appends; get returns the value of the last entry with id ≤ snap_id.

**Common wrong turn here:** appending duplicates for the same snap id, which breaks the binary search tie handling.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `hist = [[(0, 0)] for each index]`, `snap_id = 0`.
2. set: overwrite or append; snap: return snap_id then increment.
3. get: bisect_right on ids for snap_id, step back one.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["SnapshotArray", "set", "snap", "set", "get"], args = [[3], [0, 5], [], [0, 6], [0, 0]]` | `[None, None, 0, None, 5]` | the ordinary case |
| `ops = ["SnapshotArray", "snap", "snap", "get"], args = [[2], [], [], [1, 1]]` | `[None, 0, 1, 0]` | never set |
| `ops = ["SnapshotArray", "set", "set", "snap", "get"], args = [[1], [0, 4], [0, 7], [], [0, 0]]` | `[None, None, None, 0, 7]` | last set before snap wins |
| `ops = ["SnapshotArray", "set", "snap", "snap", "set", "get", "get"], args = [[1], [0, 3], [], [], [0, 9], [0, 1], [0, 0]]` | `[None, None, 0, 1, None, 3, 3]` | unchanged across snaps |
| `ops = ["SnapshotArray", "snap", "set", "snap", "get"], args = [[2], [], [1, 8], [], [1, 1]]` | `[None, 0, None, 1, 8]` | value set after the first snap |

**Common wrong turn here:** no test with several sets before one snap.

## If you got stuck
- **At step 3:** a comprehension gap. Write the array at each snapshot of the first test.
- **At step 5:** the real algorithmic difficulty. Store changes, not copies.
- **At step 7:** an implementation problem. One entry per (index, snap id); bisect on snap ids.
