# Shared Spec — structure every topic file must follow

Every numbered topic file (02–32) is written to this spec. It exists so the files are
interchangeable in use: you always know where to look for the thing you need.

---

## Top of file — the Recognition Card (one screen, no scrolling)

This is the part that gets re-read. It must fit on one screen.

```
## Recognition card

**Structure in one line:** what it is, mechanically.
**The invariant:** the single property that is true before and after every step.
**Signals in the problem statement:** the literal phrases that point here.
**Anti-signals:** phrases that look like this topic but aren't — and what they are instead.
**Cost table:** each operation, its complexity, and the one-line reason.
**Template skeleton:** 10–15 lines, the shape only.
```

---

## Second block — the Trick Index (required)

Immediately under the recognition card, before any pattern:

```
## Trick index

A numbered list of every concrete trick in this topic. One line each, in the form:

  N. <the trick, stated as a move>  —  reach for it when <the cue in the problem>.

Example:  7. Negate values to turn a min-heap into a max-heap — reach for it when you
          need the largest element repeatedly and Python only gives you heapq.
```

This is the page to scan when stuck. It is not a summary of the file; it is the file's
inventory of *moves*, phrased so that reading a cue triggers the move.

---

## Thought process — required inside every worked example

Between the problem statement and the brute force, every worked example carries:

```
**Thought process — what actually goes through your head, in order:**

1. What I notice first in the statement, and what it rules in or out.
2. The first idea I have, and why I reject it (name the concrete failure).
3. The second idea, and the observation that makes it work.
4. The moment the pattern becomes visible, and which cue triggered it.
```

Write it as first-person reasoning, including the **wrong turns**. A worked example that
only shows the winning path teaches recognition of a solution, not how to find one. The
rejected ideas are the content — say what was tempting about each and what killed it.

---

## Body — depth, in this fixed order

The body is a sequence of **patterns**, not a sequence of definitions. A "pattern" is a
reusable way of attacking a class of problems (e.g. "shrinking window on a validity
predicate"), not a data structure fact.

Each pattern is written in exactly this order — no exceptions, no reordering:

**1. Intuition, no code.**
What is actually happening, in words and a picture if one helps. If a reader can't
restate the idea after this section without looking at code, the section failed.

**2. Recognition — how to spot it in an unseen problem.**
Not "this is used for X". Instead: the specific properties of the *input and the
question* that make this pattern legal. Include at least one problem where the pattern
looks applicable and is not, with the reason.

**3. Minimal template, derived from the invariant.**
Never presented as something to memorise. Every line of the template — every pointer
move, every loop condition, every `<` vs `<=` — is justified from the invariant stated
in the recognition card. The derivation comes first, the code falls out of it.

**4. Worked LeetCode example**, in this sub-order:
   - a. Problem statement (paraphrased, with the constraints — the constraints matter)
   - b. Brute force + its complexity
   - c. The key observation that kills the brute force
   - d. Derivation from observation to algorithm
   - e. Dry run on a small input, table form, showing the state after every step
   - f. Final code (executed, verified)
   - g. Complexity, time and space, with the reason

**5. Correctness / invariant proof.**
Why it cannot miss an answer. For greedy: an exchange argument. For two pointers: why
discarding the other side is safe. For DP: why the recurrence is exhaustive and
non-overlapping. Hand-waving here is the difference between a file that works and a
file that produces false confidence.

**6. Common mistakes, each with a concrete counterexample.**
Not "be careful with off-by-one". Instead: the wrong code, the exact input on which it
breaks, and the wrong output it produces.

**7. Interview variations.**
The same pattern with the constraint twisted — duplicates allowed, unsorted input,
streaming, k instead of 2, negative numbers, in-place required.

**8. Practice problems — NO solutions.**
Grouped: entry ticket (do these before reading the file) · core · stretch. Numbers and
titles only. Solutions are never included; ask for one explicitly when stuck.

---

## End of file

- **Pattern-to-signal summary table** — one row per pattern, for scanning.
- **The five mistakes most likely to cost points** in this topic.
- **Links to related files** by number.

---

## Global rules

1. **Python 3, idiomatic.** Standard library only (`collections`, `heapq`, `bisect`,
   `functools`, `itertools`, `math`). No third-party packages.
2. **Every code block is executed before the file ships.** If it isn't runnable as
   written, it doesn't go in.
3. **Complexity claims are stated with their reason**, never bare. "O(n) — each element
   is pushed once and popped at most once" not "O(n)".
4. **Templates are derived, never asserted.** The standing rule for this whole knowledge
   base: no memorised templates. If a loop condition can't be justified from the
   invariant, the section is wrong.
5. **Counterexamples are concrete.** An input, the wrong output, the right output.
6. **Practice problems ship without solutions.**
7. Length is whatever the topic needs. Depth is the point; there is no length target.
