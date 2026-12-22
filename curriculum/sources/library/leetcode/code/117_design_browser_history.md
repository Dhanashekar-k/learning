# Design Browser History

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/design-browser-history
**Topics:** Array, Linked List, Stack, Design, Doubly-Linked List, Data Stream
**Main Pattern:** Array as a linear timeline + an integer cursor, with a truncating write
**CSV Position:** 117
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

Implement a browser's back/forward behaviour for a single tab.

| Method | Returns | Contract |
| ------ | ------- | -------- |
| `BrowserHistory(homepage)` | — | Start on `homepage`. It is the oldest page and can never be backed past. |
| `visit(url)` | `None` | Navigate to `url` **from the current page**, and discard everything that was ahead of the current page. |
| `back(steps)` | `str` | Move up to `steps` pages backwards and return the page you end up on. If fewer than `steps` are available, go as far as you can. |
| `forward(steps)` | `str` | Same, forwards. |

Details that actually change the implementation:

- **`back` and `forward` both mutate and report.** They move the cursor *and* return the URL now
  on screen — not the one you left. So the current position has to be persistent state, and the
  return value is read after the move.
- **"If you can only return x steps and `steps > x`, you will return only x steps."** That is a
  clamp, not an error. Backing 7 steps from a 2-page history lands on the homepage and returns
  it; there is no exception and no sentinel.
- **`visit` destroys the forward history.** This is the only genuinely interesting rule. After
  going back a few pages and then visiting something new, the pages you could previously have
  gone forward to are gone permanently — exactly like a real browser. It is what keeps the state
  a single line of pages rather than a tree.
- **URLs are not identities.** Visiting the same URL twice creates two separate history entries;
  nothing is deduplicated.

Constraints: URLs are 1–20 characters; `1 <= steps <= 100`; **at most 5000 calls in total**
across the three methods.

Read those constraints carefully, because they change what "optimal" means here. With at most
5000 calls and at most 100 steps per call, even a design that physically walks one page at a
time does at most 5·10⁵ pointer moves — nothing times out. This problem is not a speed puzzle.
What is being tested is whether you pick a representation in which each operation is O(1) and
the illegal states (a cursor pointing into discarded history) cannot be expressed at all.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the state in one sentence: a straight line of pages plus a cursor saying where I am.
2. Confirm the destructive rule out loud — visiting from the middle of history throws away
   everything ahead — because that is the rule that decides the data structure.
3. Confirm the clamping and confirm that `back`/`forward` return the page you land on.
4. Name a first design (two stacks) and immediately say what its cost is per step, then improve.

Something you could actually say:

> "So the state is a single linear list of pages plus a pointer to the one I'm looking at.
> `back` and `forward` just slide that pointer, clamped at the two ends — no errors, they move
> as far as they can and return where they landed. And `visit` is the interesting one: it
> appends after the current page and throws away everything that came after, so I can never
> go forward into the old branch again.
>
> The design that mirrors the description is two stacks plus a current page, but moving `k`
> steps there means physically moving `k` items between the stacks. Since 'move k steps' is
> arithmetic on a position, I'd rather hold one array and an index, so back and forward are a
> subtraction and an addition with a clamp."

---

# 3. Clarifying Questions

- Does `visit` from the middle of the history discard the forward pages, or keep them as a
  branch? *(The statement says discard — repeat it back anyway, because a candidate who does not
  mention it usually has not implemented it.)*
- Do `back` and `forward` return the page I land on, or the one I left?
- Can `steps` be 0 or negative? *(No — `1 <= steps <= 100`, so no defensive code needed.)*
- Should backing past the homepage raise, or clamp to the homepage?
- If the same URL is visited twice, are they two history entries or one? *(Two.)*
- Is there a cap on how much history a browser should keep, like the last 100 pages? *(Not in
  this problem — but it is the most natural follow-up, so it is worth asking.)*
- Roughly how many operations, and how large can `steps` get?

**Which constraints decide the design:** at most 5000 calls means the timeline never exceeds
5001 entries, so memory is a non-issue and there is no reason to evict anything. `steps <= 100`
means an O(steps) design would also pass — so the argument for the array is not "the other one
is too slow", it is "the other one does linear work for a constant-time question, and has more
state to keep consistent". URLs of ≤ 20 characters mean no interning or hashing tricks are
needed; store the strings directly.

---

# 4. What Should I Notice?

### "Move `steps` back" / "move `steps` forward"

The operations are **jumps by an offset**, not one-at-a-time steps. Whenever an API asks you to
move by a distance, ask whether your representation can do arithmetic on positions or whether it
has to traverse. An array indexed by position turns "move `k` back" into `current - k`; a linked
list or a pair of stacks turns it into `k` separate hops. Same answer, different amount of work
done to get it.

### "You will return only x steps" — clamping, on both sides

Two different bounds, and they are not symmetric in code: the low bound is the constant 0, and
the high bound is *the last live entry*, which changes as history is truncated. Most of the bugs
in this problem live in that second bound.

### "`visit` clears the forward history"

This is what keeps the structure **one line and not a tree**. Because nothing after the cursor
can ever be read again once you visit, the live state is always a *prefix* of the timeline
ending at the cursor. An array whose tail can be chopped is therefore a faithful model — you
never have to keep two competing futures alive.

It also tells you what the cursor means. `current` is not just "where I am"; it is also "how far
the history extends", because everything beyond it is provisional and dies on the next `visit`.

### `back` and `forward` return a value while changing state

So the current position must be stored, not derived. And the return statement must come **after**
the move — a small thing, but it is where a rushed implementation returns the page you were
already on.

### At most 5000 calls

The total number of entries the timeline can ever hold is bounded by the number of `visit`
calls, plus one for the homepage. That bound is also what makes truncation cheap in aggregate:
an entry can only be deleted once, and it had to be appended first.

---

# 5. Brute-Force Approach

## Intuition

This is a design problem, so the "brute force" is the naive *design*, not a slower algorithm.
The naive design is the one the problem statement describes almost word for word: keep the
**current page**, a **back stack** of pages behind it, and a **forward stack** of pages ahead of
it. Going back means popping one page off the back stack, pushing the page you were on onto the
forward stack, and repeating `steps` times. Visiting means pushing the current page onto the
back stack and emptying the forward stack.

It is a completely reasonable first answer, and it is how most people describe a browser out
loud, which is exactly why it is the right baseline to write and then criticise.

## Algorithm

1. `__init__(homepage)`: `current = homepage`, `back_stack = []`, `forward_stack = []`.
2. `visit(url)`: push `current` onto `back_stack`, set `current = url`, clear `forward_stack`.
3. `back(steps)`: while `steps > 0` and `back_stack` is non-empty, push `current` onto
   `forward_stack`, pop `back_stack` into `current`, decrement `steps`. Return `current`.
4. `forward(steps)`: the mirror image, moving pages from `forward_stack` to `back_stack`.
5. Both loops stop early when their stack runs dry — that is the clamping, expressed as a loop
   guard.

## Python Code

```python
class BrowserHistory:
    def __init__(self, homepage: str):
        self.current = homepage
        self.back_stack = []     # pages behind the current one, nearest on top
        self.forward_stack = []  # pages ahead of the current one, nearest on top

    def visit(self, url: str) -> None:
        self.back_stack.append(self.current)
        self.current = url
        self.forward_stack.clear()  # everything ahead of us is now unreachable

    def back(self, steps: int) -> str:
        while steps > 0 and self.back_stack:
            self.forward_stack.append(self.current)
            self.current = self.back_stack.pop()
            steps -= 1
        return self.current

    def forward(self, steps: int) -> str:
        while steps > 0 and self.forward_stack:
            self.back_stack.append(self.current)
            self.current = self.forward_stack.pop()
            steps -= 1
        return self.current
```

## Time Complexity

- `visit`: **O(1) amortised** for the two constant-time operations, plus the cost of discarding
  the forward stack. `list.clear()` drops the references to `f` strings, which is Θ(f) work
  inside the interpreter — but each of those entries was pushed by an earlier operation and can
  only be discarded once, so across a whole run the total discard cost is bounded by the total
  number of pushes.
- `back(steps)` and `forward(steps)`: **O(min(steps, available))**. Each iteration does one pop
  and one append. With `steps <= 100` that is up to 100 pops and 100 appends **per call**.
- Over the full 5000-call budget: at most 5·10⁵ moves. Fast in absolute terms.

## Space Complexity

**O(V)** where `V` is the number of `visit` calls: every page ever visited and not yet discarded
sits in exactly one of the two stacks or in `current`. With the given limits, at most 5001
strings.

## Why This Approach Is Too Slow / Not Ideal

Be accurate about this, because "it TLEs" would be false and an interviewer who read the
constraints will catch it.

**It passes.** 5·10⁵ list operations is a few milliseconds.

**It is still the weaker design, for two concrete reasons.**

1. **It moves data to represent a boundary.** During `back` and `forward`, the *contents* of the
   history do not change at all — only the position of the split between "behind me" and "ahead
   of me" changes. The two-stack design encodes that split as the interface between two
   containers, so the only way to move it is to physically relocate elements across it. Run
   `back(1)`, `forward(1)`, `back(1)`, `forward(1)` … and the same string is shuttled between
   the two lists forever, with no information produced by any of it. `back(100)` does 200 list
   operations to answer a question whose answer is `current - 100`.

2. **Three pieces of state that must agree.** `current`, `back_stack`, `forward_stack`. There
   are ways to write this code that leave a page in both stacks, or that lose `current` during a
   partial move. The array design has two pieces of state and a single invariant relating them,
   which is materially easier to reason about and to defend under questioning.

The specific wasted work to name: **the pages between the old and the new cursor position are
copied from one container to another purely to relocate a boundary that could have been a
number.**

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Watch a single URL during an alternating sequence `back(1)`, `forward(1)`, `back(1)`,
`forward(1)`. That one string is appended to `forward_stack`, popped, appended to `back_stack`,
popped, appended again … indefinitely. The history it belongs to is identical before and after
each pair of calls. The only thing that changed, and changed back, is **where the cursor is**.

Generalising: `back(k)` performs `k` pops and `k` appends. All `2k` of those operations exist to
express the single fact "the boundary moved `k` positions left". The cost is proportional to the
distance moved, when the distance is given to us as a number in the first place.

## What information do I wish I had?

> "I wish the boundary between 'behind me' and 'ahead of me' were a **number I can add to and
> subtract from**, rather than the seam between two containers that I have to move elements
> across."

Say it that way and the representation writes itself: if the split is a number, the pages must
live in a single ordered container that both sides share, and that container must support
random access by position — because the whole point is to land on `current - k` without visiting
the `k - 1` entries in between.

## What data structure or technique provides that?

**One Python list holding the entire timeline in visit order, plus one integer `current`.**

- `history[0]` is the homepage, `history[i]` is the page `i` steps forward from it, and
  `history[current]` is the page on screen.
- `back(k)` → `current = max(current - k, 0)`. The clamp *is* the "only x steps" rule; no loop.
- `forward(k)` → `current = min(current + k, len(history) - 1)`. Same, at the other end.
- `visit(url)` → the forward branch must die, so delete everything after `current`, append the
  new page, and step the cursor onto it.

Why deletion rather than just appending: without it, `len(history) - 1` would still point at a
page from the abandoned branch, and `forward` could walk into pages that the user can no longer
reach. This is not an optimisation — it is the rule from the statement, and it is the single
place where the array design can go wrong.

Why the deletion is affordable: each entry is appended by exactly one `visit` and deleted by at
most one later `visit`. So over an entire run, total deletion work ≤ total appends = number of
visits. Per operation that is **amortised O(1)**, even though one individual `visit` can discard
many pages at once.

## What complexity does that remove?

- `back` / `forward`: **O(steps) → O(1) worst case.** One arithmetic operation, one comparison,
  one index. At `steps = 100` that is a 200-operations-to-2-operations improvement, and it stops
  depending on `steps` at all — which matters the moment the follow-up raises the limit.
- `visit`: from "O(1) plus a Θ(f) clear" to "O(1) amortised" — the same aggregate cost, but now
  the discarding is a single slice deletion rather than a container swap.
- State: three variables down to two, with one invariant tying them together.

What it does *not* remove is the O(V) memory: every page still has to be stored, because the
user may ask to walk back through all of them. That is inherent, not a defect of the design.

---

# 7. Optimal Approach

## Core Idea

Store the timeline as a list and the position as an index. Backing and forwarding are clamped
arithmetic on the index. Visiting truncates the list at the cursor, appends, and advances.

## Why This Works

The problem's own rules guarantee the history is always a single line: the only operation that
creates a page is `visit`, and it does so immediately after the cursor while destroying anything
that was there before. So there is never more than one possible future, and a list plus an index
is not merely a convenient encoding — it is an exact one. Every state the browser can reach maps
to exactly one `(history, current)` pair, and every `(history, current)` pair with
`0 <= current < len(history)` is reachable.

The clamps are the literal reading of the statement: "if you can only return `x` steps and
`steps > x`, you will return only `x` steps" means "land on the furthest reachable page", which
for a linear timeline is `max(current - steps, 0)` going back and `min(current + steps, last)`
going forward.

## Invariant

**At all times, `history` holds exactly the live timeline in order — `history[0]` is the
homepage and `history[len(history) - 1]` is the newest reachable page — and
`0 <= current <= len(history) - 1` indexes the page on screen.**

Two consequences fall straight out:

- `back` can reach exactly `history[0 .. current - 1]` and `forward` exactly
  `history[current + 1 .. len(history) - 1]`. There is no third region, so a discarded page is
  not merely unreachable by policy — after the truncation it does not exist.
- `len(history) - 1` is always the correct upper clamp, because the truncation in `visit` is
  what keeps the list from containing dead entries.

---

# 8. Step-by-Step Optimal Algorithm

1. `__init__(homepage)`: set `history = [homepage]` and `current = 0`. The list is never empty,
   which is why no method needs an emptiness check.
2. `visit(url)`:
   1. `del history[current + 1:]` — drop the forward branch. If the cursor is already at the
      end this deletes an empty slice, which is a no-op and costs nothing.
   2. `history.append(url)`.
   3. `current += 1`. The new page is now the last entry, so `current == len(history) - 1`.
3. `back(steps)`: `current = max(current - steps, 0)`, then return `history[current]`.
4. `forward(steps)`: `current = min(current + steps, len(history) - 1)`, then return
   `history[current]`.

Step 2 must happen in that order. Appending first and truncating second deletes the page you
just added.

---

# 9. Optimal Python Solution

```python
class BrowserHistory:
    def __init__(self, homepage: str):
        self.history = [homepage]  # history[0 .. len-1] is the live timeline
        self.current = 0           # index of the page on screen

    def visit(self, url: str) -> None:
        del self.history[self.current + 1:]  # the forward branch dies here
        self.history.append(url)
        self.current += 1

    def back(self, steps: int) -> str:
        self.current = max(self.current - steps, 0)
        return self.history[self.current]

    def forward(self, steps: int) -> str:
        self.current = min(self.current + steps, len(self.history) - 1)
        return self.history[self.current]
```

---

# 10. Optimal Complexity

## Time Complexity

- `__init__`: **O(1)** — one one-element list.
- `back(steps)` and `forward(steps)`: **O(1) worst case.** One subtraction or addition, one
  comparison, one list index. Note what is absent: no dependence on `steps` and no dependence on
  the size of the history. `back(10**9)` costs the same as `back(1)`.
- `visit(url)`: **O(1) amortised**, worst case O(d) for the individual call, where `d` is the
  number of forward pages discarded. The amortisation argument: every entry enters `history`
  through exactly one `append` and leaves through at most one `del`, so summed over a run of `m`
  operations, the total deletion work is at most the total number of appends, which is at most
  `m`. Average cost per `visit` is therefore constant. Under the stated limits the total work
  across all 5000 calls is O(5000).

If a "worst-case O(1) per operation" answer is wanted, section 20 shows the one-line change that
gets it: stop truncating and instead overwrite in place, tracking the last live index yourself.

## Space Complexity

**O(V)** where `V` is the number of `visit` calls: `len(history) <= V + 1` at all times, since
every entry is either the homepage or was appended by a distinct `visit`. With at most 5000
calls and 20-character URLs, that is a handful of kilobytes. There is no auxiliary structure —
no map, no second container, no recursion.

---

# 11. Why Is This Optimal?

**Per-operation time: yes, trivially and provably.** Every method must at minimum read or write
a constant amount of state and (for `back`/`forward`) produce a string, so Ω(1) is the floor, and
this design meets it — `back` and `forward` in the worst case, `visit` in the amortised sense
(and in the worst case too with the section 20 variant).

**Space: Ω(V) is forced.** After `V` visits, the user may issue `back(1)` `V` times and must be
told `V` specific URLs in reverse order. An implementation storing fewer than `V` URLs could not
produce them, so any correct design stores Θ(V) URLs. This one stores exactly that, with no
per-entry overhead beyond a Python list slot.

The honest tradeoff to name: the array gives O(1) random access at the price of a truncation
step in `visit`; the doubly linked list in section 21 makes `visit` structurally trivial but
gives up random access, so `back`/`forward` become O(steps). There is no design that is best at
both, and for this API — where the offsets arrive as numbers — random access is the property
worth having.

---

# 12. Correctness Reasoning

**The invariant holds initially.** `history = [homepage]`, `current = 0`, so
`0 <= 0 <= len(history) - 1 = 0`, and the live timeline is exactly the homepage.

**`visit` preserves it.** Before the call, `current` indexes a live page. `del history[current +
1:]` removes exactly the pages ahead of the cursor — which the statement says become unreachable
— leaving `history` of length `current + 1` with the cursor at its end. The append makes the
length `current + 2` and the new page the last entry; `current += 1` puts the cursor on it. So
afterwards `current == len(history) - 1`, which satisfies the bound, and the list contains
exactly the reachable pages in order.

**`back` preserves it and lands correctly.** `max(current - steps, 0)` is in `[0, current]`,
which is inside `[0, len(history) - 1]` since the list is unchanged. It equals `current - steps`
when at least `steps` pages are behind us, and `0` otherwise — precisely "go as far back as you
can, at most `steps`". The returned value is read after the assignment, so it is the page landed
on.

**`forward` preserves it and lands correctly.** `min(current + steps, len(history) - 1)` is in
`[current, len(history) - 1]`. It equals `current + steps` when that many live pages are ahead,
and the last live page otherwise. Because `visit` truncated, "last live page" is exactly
`len(history) - 1` — this is where a non-truncating implementation silently becomes wrong.

**A discarded page can never be returned.** Once truncated it is not in the list, and the only
way to add entries is `append`, which adds the URL passed to `visit`. So no method can return a
page from an abandoned branch.

**No method can raise.** `history` is never empty, `current` is provably within bounds after
every operation, and both clamps are applied before the index is used.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Only the homepage exists | `BrowserHistory("home.com")` then `back(1)` → `"home.com"`, `forward(1)` → `"home.com"` | Popping an empty stack, or returning `None` | `max(0 - 1, 0) = 0` and `min(0 + 1, 0) = 0`; both clamps collapse onto the single entry |
| `steps` larger than the whole history | `a → b → c`, then `back(100)` → `"a.com"` | Omitting `max(..., 0)`: `current` goes negative and Python's negative indexing silently returns a page from the *future* instead of raising | The clamp pins it at index 0 |
| `visit` after backing up past several pages | `a → b → c → d → e`, `back(3)` → `b`, `visit(z)`, `forward(1)` → `"z.com"` | Not truncating, so `forward` walks into `c`, `d`, `e` — pages the user can no longer reach | `del history[current + 1:]` deletes all three before appending |
| `back` then `forward` by the same amount | `a → b → c → d`, `back(2)` → `b`, `forward(2)` → `"d.com"` | Off-by-one drift from mixing "pages moved" with "pages available" | The cursor is absolute, so the two operations are exact inverses whenever neither clamps |
| The same URL visited repeatedly | `visit("a.com")` twice from `a.com`, then `back(1)` → `"a.com"` | Deduplicating by URL, or keying state on the string | Entries are positions, not values; three separate slots hold the same string |
| `visit` while already at the newest page | `a → b`, `forward(1)`, `visit(c)` | A truncation that removes the current page, or an off-by-one that drops `b` | `del history[current + 1:]` deletes an empty slice — a no-op |
| `steps` at its constraint maximum on a short history | history of 2 pages, `back(100)` then `forward(100)` | Loop-based designs doing 100 iterations for 1 useful step | Both clamps resolve in one comparison, independent of `steps` |

One warning about row 3, because it decides how you test: **LeetCode's own example does not catch
the missing-truncation bug.** There the discarded branch is exactly one page long, so an
implementation that overwrites in place without truncating happens to land on the only stale slot
and prints the right answers anyway. You need a forward branch of length ≥ 2 to expose it — which
is why section 17 includes one.

---

# 14. Dry Run the Optimal Solution

The official example. `▸` marks `current`.

| # | call | `history` after | `current` after | returned |
| - | ---- | --------------- | --------------: | -------- |
| 1 | `BrowserHistory("leetcode.com")` | `[▸leetcode]` | 0 | — |
| 2 | `visit("google.com")` | `[leetcode, ▸google]` | 1 | — |
| 3 | `visit("facebook.com")` | `[leetcode, google, ▸facebook]` | 2 | — |
| 4 | `visit("youtube.com")` | `[leetcode, google, facebook, ▸youtube]` | 3 | — |
| 5 | `back(1)` | unchanged | 2 | `facebook.com` |
| 6 | `back(1)` | unchanged | 1 | `google.com` |
| 7 | `forward(1)` | unchanged | 2 | `facebook.com` |
| 8 | `visit("linkedin.com")` | `[leetcode, google, facebook, ▸linkedin]` | 3 | — |
| 9 | `forward(2)` | unchanged | `min(5, 3) = 3` | `linkedin.com` |
| 10 | `back(2)` | unchanged | 1 | `google.com` |
| 11 | `back(7)` | unchanged | `max(-6, 0) = 0` | `leetcode.com` |

The two rows that carry all the meaning are 8 and 9. At row 8 the cursor is at index 2, so
`del history[3:]` throws `youtube.com` away before `linkedin.com` is appended in its place. At
row 9, `forward(2)` therefore clamps to index 3 and returns `linkedin.com` — if `youtube.com`
were still in the list, this row would wrongly return it. Rows 9 and 11 are the two clamps
firing, at the high and low end respectively.

---

# 15. How I Would Explain This While Coding

> "The state is one list and one index. The list is the timeline in order, index 0 is the
> homepage, and `current` is the page on screen — I'll keep the invariant that `current` is
> always a valid index into a list that only ever contains reachable pages.
>
> `back` is `current = max(current - steps, 0)` and then return the page there. The `max` is the
> problem's 'you can only go as far as you can' rule. `forward` is the mirror image with `min`
> against `len(history) - 1`, and the `- 1` is the part I want to say out loud, because
> forgetting it walks off the end.
>
> `visit` is the one with real content: the pages ahead of me become unreachable, so I delete
> the slice after the cursor first, then append, then step the cursor onto the new page. Order
> matters — if I append before deleting, I delete the page I just added. The deletion looks
> linear, but each page is appended once and deleted at most once, so it's constant amortised.
>
> The alternative is two stacks, which is closer to how you'd describe a browser out loud, but
> moving `k` steps there means physically moving `k` items across a boundary, when the boundary
> could just be a number."

---

# 16. How I Should Code It in an Interview

1. Write `__init__` first and say the invariant while you write it: *the list is never empty, and
   `current` is always a valid index into it.* Every later method leans on that.
2. Write `visit` next, not `back` — it is the only method with a decision in it, and doing it
   first means the clamps you write afterwards are against a list you already know is clean.
3. In `visit`, write the three lines **in this order**: delete the tail, append, advance the
   cursor. Then narrate why the order is forced.
4. Write `back`, then `forward` as its mirror. Say "max against 0" and "min against
   `len(history) - 1`" as you type them, and point out that the `- 1` is the difference between
   an index and a length.
5. Return `self.history[self.current]` **after** the assignment in both methods.

Order-of-operations and index traps to state explicitly:

> - **Truncate before appending.** `history.append(url)` followed by
>   `del history[current + 1:]` deletes the page you just added, and the following `current += 1`
>   then points one past the end.
> - **`len(self.history) - 1`, not `len(self.history)`.** Clamping to the length puts the cursor
>   one past the last page, and the very next read is an `IndexError`.
> - **Do not skip `max(..., 0)` because "Python handles negative indices".** It does — that is
>   the danger. With `history = [a, b, c]` and `current = 1`, an unclamped `back(2)` sets
>   `current = -1` and `history[-1]` cheerfully returns `c`, a page from the *future*. A larger
>   overshoot like `back(5)` gives `-4` and finally raises. So the bug is silent for small
>   overshoots and loud for large ones — the worst combination.
> - **`visit` truncates unconditionally**, including when the cursor is already at the end. Do
>   not guard it with an `if`; the empty-slice delete is already a no-op and the guard is just
>   another branch to get wrong.
> - **Do not reset `current` to 0 in `visit`.** The new page goes *after* the current one, not at
>   the start of history.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
["BrowserHistory","visit","visit","visit","back","back","forward","visit","forward","back","back"]
[["leetcode.com"],["google.com"],["facebook.com"],["youtube.com"],[1],[1],[1],["linkedin.com"],[2],[2],[7]]
Expected: [null,null,null,null,"facebook.com","google.com","facebook.com",null,"linkedin.com","google.com","leetcode.com"]
The official sequence. Catches basic wiring: returning the page you left instead of the one you
landed on, and a missing clamp on the final back(7).
```

```text
visit a→b→c→d from homepage a.com, then back(2) → "b.com", visit("z.com"), forward(1)
Expected: "z.com"
The test the official example cannot do. With a forward branch two pages long, an implementation
that overwrites in place without truncating (or without tracking a last-live index) returns
"d.com" — a page that should no longer exist.
```

```text
BrowserHistory("home.com") then back(1), back(100), forward(1), forward(100)
Expected: "home.com" four times
A history of length one. Catches popping an empty stack, and catches both missing clamps at
once.
```

```text
a → b → c, then forward(100)
Expected: "c.com"
Catches clamping to len(history) instead of len(history) - 1, which raises IndexError on the
next read.
```

```text
a → b → c → d, then back(2), forward(2), forward(1)
Expected: "b.com", "d.com", "d.com"
Round-trip with no clamping, then a clamp at the top. Catches off-by-one drift between "steps
moved" and "steps available".
```

---

# 18. Common Interview Mistakes

- **Forgetting that `visit` destroys the forward history.** The most common wrong answer, and the
  official example will not catch it if you overwrite in place — you need a discarded branch of
  length ≥ 2 to expose it.
- **Looping `steps` times in the array design.** Writing `for _ in range(steps): if current > 0:
  current -= 1` is correct but throws away the whole point of holding an index.
- **Clamping with `len(self.history)`** instead of `len(self.history) - 1`, so the cursor can sit
  one past the end.
- **Omitting `max(..., 0)` on the back clamp**, relying on the fact that "it didn't crash in
  testing". Python's negative indexing turns this into a silent wrong answer.
- **Returning before moving**, so `back(1)` reports the page you were already on.
- **Returning `self.history[-1]`** in `forward` instead of `self.history[self.current]` — right
  answer only when the cursor happened to end at the last page.
- **Storing the history as a set or dict keyed by URL.** Positions matter and URLs repeat; there
  is nothing to deduplicate.
- **Not saying which operations are O(1) and which are amortised.** For a design question the
  per-operation complexity table *is* the answer, and "visit is amortised O(1) because each entry
  is appended once and deleted at most once" is the sentence that shows you understand your own
  design.

---

# 19. Pattern Recognition

## Main Pattern

**Linear timeline in an array + a cursor index**, with a destructive write that truncates
everything after the cursor. This is the undo/redo pattern: `current` is the undo pointer, and
performing a new action invalidates the redo tail.

## What clues should make me think of it?

- The state is a **sequence with a position in it**, and the operations move that position.
- Movement is specified as an **offset** (`steps`), not "one at a time" — offsets want random
  access.
- There is an operation that **invalidates the tail** ("clears the forward history", "clears the
  redo stack", "truncates after the cursor"), which guarantees the state is a single line rather
  than a branching structure.
- Nothing is ever inserted or deleted in the *middle*; all mutation happens at the cursor's tail.

## When should I NOT use this pattern?

- When you must **preserve the branches** instead of discarding them. Then the history is a tree
  of pages with a pointer to the current node, and "forward" needs a policy for which child to
  follow.
- When elements are inserted or deleted **in the middle** of the sequence. An array costs O(n)
  per shift there, and a linked list becomes the right answer.
- When the history must be **bounded** and old entries evicted from the front. Then indices from
  the front keep sliding; use a deque or a ring buffer and store the cursor as an offset from the
  live front.
- When the cursor moves by **one** at a time and edits happen *at* the cursor — that is a text
  editor, and there the two-stack (gap buffer) design is the correct one, because insertion at
  the cursor is O(1) for stacks and O(n) for an array. The deciding question is always: *are the
  edits at the cursor, or are the jumps by offset?*

## Related pattern

**Design a Text Editor** (LeetCode 2296) is the instructive contrast — same "cursor over a
sequence" shape, opposite conclusion, because that API inserts and deletes at the cursor rather
than jumping by offset. **Min Stack** and **Design Circular Queue** are the other members of the
"pick the representation, then prove the per-operation costs" family. And the general version of
this problem — an undo/redo stack — is the same code with actions in place of URLs.

---

# 20. Interview Follow-Ups

**"Make `visit` worst-case O(1), not amortised."**
Stop deleting. Overwrite in place and remember how far the live timeline extends with a `last`
index; `forward` clamps against `last` instead of `len(history) - 1`. Entries beyond `last`
remain in memory as garbage, which is the price of dropping the truncation:

```python
class BrowserHistory:
    def __init__(self, homepage: str):
        self.history = [homepage]
        self.current = 0
        self.last = 0  # highest index forward() is still allowed to reach

    def visit(self, url: str) -> None:
        self.current += 1
        if self.current < len(self.history):
            self.history[self.current] = url  # overwrite in place, never truncate
        else:
            self.history.append(url)
        self.last = self.current  # everything beyond `current` is now dead

    def back(self, steps: int) -> str:
        self.current = max(self.current - steps, 0)
        return self.history[self.current]

    def forward(self, steps: int) -> str:
        self.current = min(self.current + steps, self.last)
        return self.history[self.current]
```

The trap here is that `last` is now the *only* thing making discarded pages unreachable — drop
that line and stale pages come back, which is exactly the bug the official example fails to
catch.

**"Cap the history at the most recent K pages."**
Switch to a `collections.deque(maxlen=K)` or a ring buffer. The complication is that appending
can now evict from the front, which shifts every logical position by one, so `current` should be
stored as an offset from the live front and decremented whenever an eviction happens. Backing
past the oldest surviving page clamps there rather than at the original homepage.

**"Support multiple tabs."**
One instance per tab, held in a dict keyed by tab id. Nothing about the data structure changes;
if tabs can be duplicated, the new tab needs a copy of the list up to the cursor.

**"Real browsers keep a session-history *tree* — what if `visit` must not discard the branch?"**
Then the state is a tree with the cursor at a node: `visit` adds a child, `back` moves to the
parent, and `forward` needs a rule for which child (most recently visited, typically). Back
becomes O(steps) again unless you also keep depth-indexed ancestor pointers.

**"What if `steps` can be up to 10⁹?"**
The array design already handles it — the clamps do not care how large `steps` is. Every
loop-based design degrades linearly, which is the cleanest argument for preferring arithmetic
over traversal.

**"Persist history across restarts."**
Append the timeline to a log file and store the cursor; truncation becomes a logical marker
rather than a physical delete, which is essentially the `last`-index variant written to disk.

**"Memory is tight and URLs repeat."**
Intern the strings: a dict from URL to an integer id, and store ids in the timeline. Same
asymptotics, much smaller constant when the same handful of sites recur.

---

# 21. Alternative Optimal Approach

**Doubly linked list.** Each page is a node with `prev` and `next`; the object holds only a
pointer to the current node.

```python
class Page:
    __slots__ = ("url", "prev", "next")

    def __init__(self, url: str):
        self.url = url
        self.prev = None
        self.next = None


class BrowserHistory:
    def __init__(self, homepage: str):
        self.current = Page(homepage)

    def visit(self, url: str) -> None:
        fresh = Page(url)
        fresh.prev = self.current
        self.current.next = fresh  # overwriting .next orphans the whole forward chain
        self.current = fresh

    def back(self, steps: int) -> str:
        while steps > 0 and self.current.prev is not None:
            self.current = self.current.prev
            steps -= 1
        return self.current.url

    def forward(self, steps: int) -> str:
        while steps > 0 and self.current.next is not None:
            self.current = self.current.next
            steps -= 1
        return self.current.url
```

- **`visit`: O(1) worst case**, and notice how clean the destructive rule becomes — reassigning
  `current.next` orphans the entire forward chain in one statement, with no index arithmetic and
  no truncation to get wrong. This is the design's real selling point.
- **`back` / `forward`: O(steps)** — up to 100 hops per call here. There is no random access to
  recover; that is intrinsic to linked structures.
- **Space: O(V)**, with a heavier constant than the array: one object plus two pointers per page
  instead of one list slot. A Python detail worth knowing — the orphaned chain contains mutual
  `prev`/`next` references, so it forms reference cycles and is reclaimed by the cyclic garbage
  collector rather than immediately by reference counting.

**Which to write in an interview:** the array. It is shorter, it makes `back`/`forward` O(1), and
the amortised argument for `visit` is easy to state. Bring up the linked list when the
interviewer pushes on worst-case `visit` cost, or when they ask what changes if history must
support insertion in the middle — and say plainly that it trades O(1) jumps for O(1)
truncation, since that tradeoff is the whole comparison.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Array timeline + integer cursor, with a truncating write (undo/redo shape)
**Brute Force:** Two stacks (back / forward) plus a current page, moving items one at a time
**Brute Time:** O(steps) per `back`/`forward` — up to 200 list operations per call
**Bottleneck:** Data is physically shuttled between two containers only to relocate a boundary
that could be an integer
**Key Insight:** `visit` destroys the forward history, so the state is always a single line —
which makes "list + index" an exact model, and "move k steps" pure arithmetic
**Optimal Algorithm:** `visit` → `del history[current+1:]`, append, `current += 1`;
`back` → `current = max(current - steps, 0)`; `forward` → `current = min(current + steps,
len(history) - 1)`; return `history[current]`
**Optimal Time:** O(1) for `back`/`forward` (worst case), O(1) amortised for `visit`
**Optimal Space:** O(V), one entry per visit plus the homepage
**Invariant:** `history` holds exactly the reachable pages in order and
`0 <= current <= len(history) - 1`
**Main Edge Case:** `visit` after backing up ≥ 2 pages — the whole forward branch must die
**Main Coding Trap:** Truncate *before* appending, clamp forward at `len(history) - 1`, and
clamp back at 0 (an unclamped negative index silently returns a future page)

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by title, by LeetCode slug (`design-browser-history`) and by normalised
filename produced no implementation to compare against.

If one turns up later, four checks decide whether it is correct: (a) does `visit` discard the
entire forward branch (test it with a branch of length ≥ 2, since the official example does not),
(b) is `forward` clamped to the last *live* index rather than to the list length, (c) is `back`
clamped at 0 rather than relying on Python's negative indexing, and (d) are `back`/`forward` O(1)
rather than looping `steps` times.
