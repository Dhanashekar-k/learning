# Trees — practice kit

Everything you have to *do*. 60 checks across 10 files.

## Setup

Python 3 only. No dependencies. Unzip anywhere and:

```
cd trees-practice
python3 run_all.py
```

`run_all.py` is the dashboard — it runs every checker, shows what's left, and names the next
unwritten function. Run it whenever you want to see where you are.

## The files

| file | checks | what it is |
|---|---|---|
| `tree.py` | — | the harness. `build` `dump` `show` `stats` `bst_from` `perfect` `chain` `same`. Don't edit. |
| `block0.py` | 6 | warm-ups — the frame, six times |
| `block1.py` | 8 | **the frame + the three shapes** — everything else is an instance of this |
| `block2.py` | 4 | iterative traversals |
| `block3.py` | 6 | BFS and levels |
| `block4.py` | 7 | binary search trees |
| `block5.py` | 4 | construction + serialization |
| `block6.py` | 7 | the twelve idioms |
| `block9.py` | 10 | the gaps (`greater_sum_tree` is the only algorithmic one — it's starred) |
| `exit_test.py` | 4 | **the gate.** Timed. No notes. |
| `drill.py` | 4 | four **unseen** mediums — the only transfer test |

## How to work

Replace each `return TODO` with your solution. Then run that file, or `run_all.py` for everything.

**Before writing any function, say the three questions out loud:**

1. **down** — what does my parent have to tell me that I can't see from here?
2. **up** — what does my parent need from me?
3. **base** — what do I return for the empty tree?

Then run the contract test: *if my children hand me exactly X, can I produce X for my parent?*
A "no" means your return type is too small — widen it, or return the ingredient and accumulate the
answer on the side.

## Two rules that matter

**When a checker fails, read the counterexample — don't re-read the notes.** Every battery is built
so the first failing input *is* the diagnosis:

| failing input | what it means |
|---|---|
| `min_depth` on `[2,null,3,null,4,null,5,null,6]` → 1 | you used plain `1+min(l,r)`; `min` picks the phantom 0 from the missing child |
| `has_path_sum` on `[]` target 0 → True | your base case is `None` when it must be *leaf* |
| `is_balanced` on `[1,2,2,3,3,null,null,4,4]` → True | a bare bool isn't composable |
| `diameter` on `[1,null,2,3,4,5,null,null,6]` → 3 | you assumed the path crosses the root |
| `path_sum_iii` on `[-1,-1,-1]` target 0 → 1 | missing `seen[running] -= 1` on the way back up |
| `path_sum_ii` → `[[], []]` | `out.append(path)` instead of `path[:]` — every entry aliases one list |
| `is_cousins` on `[1,2,2,3,null,null,4]` → False | you compared parent *values* instead of identity |
| `BSTIterator` "stored 8191 nodes" | you flattened the tree in `__init__`; push only the left spine |

**Do `exit_test.py` cold, in one sitting.** It starts a clock when you open the file. If you've just
written block4's `is_valid_bst` and immediately open the exit test, the timing means nothing. Leave a
gap. Target is 14 minutes for all four items.

**Do `drill.py` last.** It's the only file whose solutions you haven't read, so it's the only one
that measures transfer rather than recall. Narrate it out loud — your loop is in-person on LiveCode
with someone watching you type, and silent coding is a different skill from the one being graded.

## If you run short on time

The three that matter: **`block1.py`** (the frame), **`exit_test.py`** (the gate),
**`drill.py`** (transfer). The gate alone is five functions and one list.

## notes/

The nine teaching documents plus the full 248-problem tree+graph index, for reference while you work.
