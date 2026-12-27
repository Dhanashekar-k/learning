# 1472. Design Browser History: model 7-step loop

[LeetCode 1472](https://leetcode.com/problems/design-browser-history/) · Day 27, mock interview · Best tool: an array with a current index and a logical end (arrays, Day 2; stacks, Day 8).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 5000 calls; steps up to 100; URLs up to 20 characters [Likely].
- Anything reasonable passes; the aim is O(1) per call [Certain].

**Common wrong turn here:** keeping forward history after a new visit.

## 2. Contract
- **Input:** `BrowserHistory(homepage)`, then `visit(url)`, `back(steps)`, `forward(steps)`.
- **Output:** `back` and `forward` move at most `steps` pages (stopping at the ends) and return the current URL; `visit` goes to url and erases all forward history [Certain].
- **Edge cases the output must handle:**
  - stepping past the start or end (clamp);
  - a visit after going back (forward history disappears);
  - back or forward with no history.

**Common wrong turn here:** clamping incorrectly and returning an index error.

## 3. Brute force
A Python list of pages and an index; `visit` slices the list to `[:index + 1]` and appends. Time O(n) per visit (the slice copies), O(1) otherwise; space O(n) [Certain].

**Common wrong turn here:** forgetting the slice, so old forward pages come back.

## 4. Target complexity
O(1) per call (amortised) [Certain].

**Common wrong turn here:** linked lists with O(steps) walks (fine here, steps ≤ 100).

## 5. Redundancy
> Slicing copies the whole history on every visit, though the forward pages only need to be forgotten, which a separate "logical end" index does in O(1) by overwriting.

**Common wrong turn here:** "slicing is slow" without the logical end.

## 6. Tool and invariant
> Keep `pages`, the current index `cur` and `last`, the index of the last valid page: visit writes at `cur + 1` (overwriting or appending) and sets `last = cur`; back sets `cur = max(0, cur − steps)`, forward sets `cur = min(last, cur + steps)`.

**Common wrong turn here:** letting forward go up to `len(pages) − 1` instead of `last`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `pages = [homepage]`, `cur = last = 0`.
2. `visit`: `cur += 1`; overwrite or append; `last = cur`.
3. `back`/`forward`: clamp and return `pages[cur]`.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["BrowserHistory", "back", "forward"], args = [["a.com"], [1], [1]]` | `[None, "a.com", "a.com"]` | no history |
| `ops = ["BrowserHistory", "visit", "visit", "back", "visit", "forward"], args = [["a"], ["b"], ["c"], [1], ["d"], [1]]` | `[None, None, None, "b", None, "d"]` | visit clears forward |
| `ops = ["BrowserHistory", "visit", "back", "back", "forward", "forward", "forward"], args = [["h"], ["x"], [5], [1], [1], [3], [1]]` | `[None, None, "h", "h", "x", "x", "x"]` | clamping |
| `ops = ["BrowserHistory", "visit", "visit", "visit", "back", "forward"], args = [["1"], ["2"], ["3"], ["4"], [2], [1]]` | `[None, None, None, None, "2", "3"]` | multi-step moves |

**Common wrong turn here:** no test of forward after a visit (the second row).

## If you got stuck
- **At step 3:** a comprehension gap. Track the page list through the second test.
- **At step 5:** the real algorithmic difficulty here is small: a logical end replaces deleting.
- **At step 7:** an implementation problem. Clamp with `last`, not with the list length.
