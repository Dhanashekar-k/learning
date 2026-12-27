# 25. Reverse Nodes in k-Group: model 7-step loop

[LeetCode 25](https://leetcode.com/problems/reverse-nodes-in-k-group/) · Day 14, coverage set · Tools allowed: Days 1 to 14 (in-place list reversal and dummy heads from Day 12).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 5000 nodes; `1 ≤ k ≤ n`; node values may not be changed, only links; the follow-up asks for O(1) extra memory [Likely].
- Size allows anything linear; the difficulty is the pointer bookkeeping, not the complexity [Certain].

**Common wrong turn here:** swapping values instead of nodes, which the statement forbids.

## 2. Contract
- **Input:** the head of a list and k.
- **Output:** the head after reversing each consecutive block of k nodes; a final block shorter than k stays as it is [Certain].
- **Edge cases the output must handle:**
  - k = 1 (unchanged);
  - k = n (the whole list reversed);
  - n a multiple of k (no leftover);
  - a leftover shorter than k.

**Common wrong turn here:** reversing the short leftover block too.

## 3. Brute force
Collect the nodes into an array, reverse each full slice of k, then relink the nodes in array order. Time O(n), space O(n) [Certain].

**Common wrong turn here:** creating new nodes, which changes node identity.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** recursion, which uses O(n/k) stack and so misses the follow-up.

## 5. Redundancy
> The array stores every node only to remember each block's boundaries, though for each block you need just the node before it and the node after it, which a k-step look-ahead finds.

**Common wrong turn here:** "the array costs memory" without saying what must be remembered instead.

## 6. Tool and invariant
> Keep `prev`, the last node of the already-processed part (a dummy at first); if k nodes follow it, reverse exactly those k in place so they point back towards the node after the block, then link `prev` to the block's new head and move `prev` to its new tail (the old first node).

**Common wrong turn here:** reversing before checking that k nodes remain.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dummy.next = head`, `prev = dummy`.
2. Loop: walk k steps from `prev` to find `kth`; if it runs out, stop. Let `nxt = kth.next`.
3. Reverse the k nodes starting at `prev.next` with `cur.next` pointing to `nxt` initially; `first = prev.next`, set `prev.next = kth`, `prev = first`.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3, 4, 5], k = 2` | `[2, 1, 4, 3, 5]` | leftover of one |
| `head = [1, 2, 3, 4, 5], k = 3` | `[3, 2, 1, 4, 5]` | leftover of two kept |
| `head = [1, 2, 3, 4, 5], k = 1` | `[1, 2, 3, 4, 5]` | k = 1 |
| `head = [1, 2, 3, 4, 5, 6], k = 6` | `[6, 5, 4, 3, 2, 1]` | k = n |
| `head = [1], k = 1` | `[1]` | one node |
| `head = [1, 2, 3, 4, 5, 6, 7, 8], k = 4` | `[4, 3, 2, 1, 8, 7, 6, 5]` | exact multiple |

**Common wrong turn here:** losing the link from one reversed block to the next.

## If you got stuck
- **At step 3:** a comprehension gap. Draw five boxes and redraw the arrows for k = 2.
- **At step 5:** the real algorithmic difficulty here is small: each block needs only its predecessor and its successor.
- **At step 7:** an implementation problem. Look ahead k nodes first, start the reversal pointing at the successor, and move `prev` to the old first node.
