# Block 8 — Exit test and cold drill

**60 min.** This is the only block that cannot be read. Every other block was information; this one
is a measurement.

**Files:** `~/Desktop/leetcode/exit_test.py`, `~/Desktop/leetcode/drill.py`.

---

## Where you actually are

Eight blocks taught. **0 of 51 functions written.**

| file | functions | written |
|---|---|---|
| `block0.py` | 6 | 0 |
| `block1.py` | 8 | 0 |
| `block2.py` | 4 | 0 |
| `block3.py` | 6 | 0 |
| `block4.py` | 7 | 0 |
| `block5.py` | 5 | 0 |
| `block6.py` | 7 | 0 |
| `exit_test.py` | 5 | 0 |
| `drill.py` | 4 | 0 |
| | **52** | **0** |

You asked me in your first message to hold you to the exit test and not mark trees done until you
pass. So: **trees is not done.** Everything above is scaffolding around a skill that only exists once
you've produced it from a blank editor, and Wednesday samples the production, not the recognition.

The good news is the remaining work is small. The exit test is **14 minutes** at target pace. Even at
triple that it's under an hour, and it converts eight blocks of reading into something you can rely
on.

---

# Part 1 — The exit test · 20 min

```
cd ~/Desktop/leetcode && python3 exit_test.py
```

**No notes. No autocomplete. No LeetCode tab.** The script starts a clock when you open the file and
reports elapsed time against a 14-minute target.

| # | Item | Target |
|---|---|---|
| 1 | `level_order` — LC 102, cold | 4 min |
| 2 | `is_valid_bst_bounds` **and** `is_valid_bst_inorder` — LC 98 both ways | 6 min |
| 3 | `KILLER` — the tree that defeats the naive local BST check, as a list | 1 min |
| 4 | `diameter` (LC 543), then convert it to `max_path_sum` (LC 124) | 3 min |

The test batteries are the discriminating cases from the whole day, not the easy ones:

- **102** includes `[]`, `[1]`, and a 7-node perfect tree — the last one catches the
  `while i < len(q)` boundary bug.
- **98** includes `[3,null,4,2]`, `[5,4,6,null,null,3,7]`, `[1,1]`, `[-2147483648]` and
  `[2147483647]` — the local-check killers, the duplicate case, and both int32 sentinel traps.
- **543** includes `[1,null,2,3,4,5,null,null,6]` — the tree where the longest path misses the root.
- **124** includes `[-3]`, `[-2,-1]`, `[2,-1,-1,9,null,null,9]`, `[5,-1,3]` and `[0,-1,0]` — seeding
  `best = 0` fails, dropping the `max(0, …)` clamp fails, and clamping `node.val` too fails.

**Item 3 is graded properly, not by string match.** The script builds your tree and checks two things:
the naive local check must call it **valid**, and it must actually **not** be a BST. Verified against
both wrong answers:

| your `KILLER` | verdict |
|---|---|
| `[3,null,4,2]` | **PASS** — 3 nodes; naive says valid, it is not |
| `[2,1,3]` | FAIL — *"IS a valid BST — it must not be"* |
| `[5,1,4,null,null,3,6]` | FAIL — *"the naive check already rejects it"* (this is LC 98's own sample) |

**A failing item names the block to redo** — item 1 → block 3, items 2–3 → block 4, item 4 → blocks 1
and 7. Don't re-read everything; re-read the one thing.

---

# Part 2 — The cold drill · 40 min

```
cd ~/Desktop/leetcode && python3 drill.py
```

Four **unseen** mediums. None of them appears anywhere in blocks 0–7, and each one exercises a
different shape from Block 1. 10 minutes each. **Narrate out loud** — your loop is in-person on
LiveCode with someone watching your editor, and silent coding is a different skill from the one being
graded.

| LC | Problem | Shape it tests |
|---|---|---|
| **1448** | Count Good Nodes | shape 2 — top-down, carry the running max |
| **1026** | Max Difference Between Node and Ancestor | shape 2 — carry running min *and* max |
| **1372** | Longest ZigZag Path | shape 3 — accumulator with a **tuple** return |
| **2265** | Count Nodes Equal to Average of Subtree | widened return — `(sum, count)` |

**Before writing a line of any of them, say the four things out loud:**

1. the expected complexity, inferred from the constraints
2. the brute force
3. the likely bottleneck
4. the most dangerous edge case

**Then name the shape before you name the code.** That ordering is the habit; the code is downstream
of it.

The drill prints a shape hint on failure — but only *after* you've failed, which is the right time
for it. All four were verified against independent brute forces over **3,000 random trees each, 0
mismatches**, so the expected values are trustworthy.

**Pass mark: 3 of 4, with clean narration.**

**One warning about `2265`:** every leaf trivially equals its own subtree average, so the answer is
never below the leaf count. I got this wrong myself while building the drill — I hand-guessed 2 for
`[5,2,8,1,3]` when the answer is 4. Which is the day's recurring lesson: **compute expected values,
don't estimate them.** I did it twice today, once here and once on your notes in Block 7.

---

# Part 3 — The debrief

For each drill problem, whether it passed or not, answer:

1. **Which shape was it, and how fast did you see it?** If it took more than 60 seconds, that's the
   gap — not the code.
2. **Where would the round have been lost?** Silence longer than ~20 seconds, a wrong base case, a
   complexity claim you couldn't defend, or an edge case the interviewer had to name for you.
3. **What was the most dangerous edge case, and did you test it before saying "done"?**

Repair the same day. A drill you don't debrief is just a quiz.

---

# What "done" looks like

```
  SCORE 4/4      elapsed since opening the file: 12.3 min   (target 14)
  TREES IS DONE.
```

Then, and only then, `00-syllabus.md` item 10 flips from **TAUGHT — EXIT TEST OUTSTANDING** to
**CLOSED**, and Monday is graphs.

---

## The one-line summary of the whole day

> **A tree problem is solved at the contract, not in the code.** Decide what goes down, what comes
> up, and what the empty tree returns — then check whether your children's answer is enough to build
> your own. If it isn't, the return type is too small, and there are exactly two fixes: widen it, or
> return the ingredient and accumulate the answer on the side.

Everything in eight blocks is that sentence plus the counterexamples that prove you got it wrong.
