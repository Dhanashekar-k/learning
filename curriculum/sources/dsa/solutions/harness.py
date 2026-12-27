"""Checker harness for the DSA 50 model loops and solutions (curriculum/sources/dsa/solutions/<id>/).

solutions.md is the only copy of the code. Every ```python block under "## Brute force" and under each
"## Approach k: <name>" heading is executed here, so the code you read in the app is the code that was tested.
loop.md's step 7 table of adversarial tests is parsed too, and every approach must give its expected outputs.

A check.py describes only the inputs and how outputs are compared:

    import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from harness import *

    def gen(rng):                      # one small random input, as a tuple of arguments
        n = rng.randint(2, 8)
        return ([rng.randint(-5, 5) for _ in range(n)], rng.randint(-10, 10))

    run(__file__, method="twoSum", gen=gen, edge=[([3, 3], 6)], big=lambda: [(list(range(10**4)), 19997)],
        norm=sorted)

Options of run():
  method     the Solution method to call (or cls=... and design=True for a design problem: each input is a list
             of (name, args) operations, the first being the constructor; outputs are compared call by call)
  gen        rng -> args tuple; called n times (default 400, at least 300 is required)
  edge       list of args tuples, hand-picked (empty, single element, duplicates, negatives, extremes)
  big        () -> list of args tuples at the maximum constraint size; every non-brute approach is timed on
             each and must finish under `limit` seconds; the approaches must also agree with each other there
  call       (obj, args) -> output, when the output is not simply the return value (in-place problems, trees)
  norm       output -> comparable value (sorted for "any order" answers); default: the output itself
  validate   (args, out, ref) -> bool, when several answers are valid; ref is the brute force's output
             (or the expected output from loop.md)
  from_loop  dict of loop.md keyword arguments -> args tuple (default: by the method's parameter names)
  ns         extra names LeetCode defines for the problem (for example a Node class)

Run one checker:  python3.14 check.py      Run a block:  python3.14 curriculum/tools/check_solutions.py --block 1
"""
import ast, copy, inspect, os, random, re, sys, time, zlib
from typing import Dict, List, Optional, Set, Tuple

sys.setrecursionlimit(20000)
MIN_RANDOM = 300


# ------------------------------------------------------------------ LeetCode's helper classes and builders
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def linked(vals):
    """Python list -> linked list (None for [])."""
    head = None
    for v in reversed(vals):
        head = ListNode(v, head)
    return head


def linked_vals(head, limit=10 ** 6):
    out = []
    while head is not None and len(out) < limit:
        out.append(head.val)
        head = head.next
    return out


def tree(vals):
    """LeetCode level-order list with None for missing children -> tree (None for [])."""
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    q, i = [root], 1
    for node in q:
        if i >= len(vals):
            break
        if vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root


def tree_vals(root):
    """Tree -> LeetCode level-order list, trailing Nones removed."""
    out, q = [], [root]
    for node in q:
        if node is None:
            out.append(None)
            continue
        out.append(node.val)
        q.append(node.left)
        q.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def rand_tree_vals(rng, n, lo, hi):
    """A random tree shape with n nodes and values in [lo, hi], as a level-order list."""
    if n == 0:
        return []
    root = TreeNode(rng.randint(lo, hi))
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        node, side = slots.pop(rng.randrange(len(slots)))
        child = TreeNode(rng.randint(lo, hi))
        setattr(node, side, child)
        slots += [(child, "left"), (child, "right")]
    return tree_vals(root)


def rand_bst_vals(rng, n, lo, hi):
    """A random binary search tree with n distinct values in [lo, hi] (random insertion order), as a level-order list."""
    root = None
    for v in rng.sample(range(lo, hi + 1), n):
        node = TreeNode(v)
        if root is None:
            root = node
            continue
        cur = root
        while True:
            side = "left" if v < cur.val else "right"
            if getattr(cur, side) is None:
                setattr(cur, side, node)
                break
            cur = getattr(cur, side)
    return tree_vals(root) if root else []


def chain_tree_vals(n, val=1):
    """A path-shaped tree (every node a right child), the worst case for recursion depth."""
    root = cur = TreeNode(val)
    for _ in range(n - 1):
        cur.right = TreeNode(val)
        cur = cur.right
    return tree_vals(root)


# ------------------------------------------------------------------ reading solutions.md and loop.md
SECTION = re.compile(r"^## +(.+?)\s*$")
FENCE = re.compile(r"^```(\S*)\s*$")


def md_sections(text):
    """[(heading, body lines)] for the level-2 sections of a Markdown file (fenced code respected)."""
    out, cur, body, infence = [], None, [], False
    for line in text.split("\n"):
        if line.strip().startswith("```"):
            infence = not infence
            body.append(line)
            continue
        m = None if infence else SECTION.match(line)
        if m:
            if cur is not None:
                out.append((cur, body))
            cur, body = m.group(1), []
        else:
            body.append(line)
    if cur is not None:
        out.append((cur, body))
    return out


def python_blocks(lines):
    blocks, cur = [], None
    for line in lines:
        s = line.strip()
        if cur is None and s.startswith("```"):
            cur = [] if s[3:].strip().lower() in ("python", "py", "python3") else False
        elif cur is not None and s == "```":
            if cur is not False:
                blocks.append("\n".join(cur))
            cur = None
        elif cur not in (None, False):
            cur.append(line)
    return blocks


def approaches(md_path):
    """[(name, code)]: the brute force first, then each approach. Every Python block must compile."""
    text = open(md_path, encoding="utf-8").read()
    out = []
    for head, body in md_sections(text):
        blocks = python_blocks(body)
        for i, b in enumerate(blocks):
            compile(b, f"{md_path}:{head}:block{i + 1}", "exec")
        if head.lower() == "brute force" or re.match(r"approach \d+:", head, re.I):
            if not blocks:
                raise AssertionError(f"{md_path}: section '{head}' has no python code")
            out.append((head, "\n\n".join(blocks)))
    if not out or out[0][0].lower() != "brute force":
        raise AssertionError(f"{md_path}: the first coded section must be '## Brute force'")
    if len(out) < 2:
        raise AssertionError(f"{md_path}: no '## Approach k: ...' section")
    return out


def _cell_code(cell):
    m = re.findall(r"`([^`]*)`", cell)
    return " ".join(m) if m else cell.strip()


def loop_tests_text(text):
    """The step 7 table of a loop.md text: [(kwargs dict, expected value)]."""
    sec = [b for h, b in md_sections(text) if h.lower().startswith("7.")]
    if not sec:
        raise AssertionError("no step 7 section")
    rows = [l for l in sec[0] if l.strip().startswith("|")]
    tests = []
    for r in rows[2:]:                                   # header and separator rows first
        # GitHub-style tables: a pipe inside a cell is written "\\|" (marked renders it as "|")
        cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))]
        if len(cells) < 2:
            continue
        inp, exp = _cell_code(cells[0]), _cell_code(cells[1])
        call = ast.parse(f"f({inp})", mode="eval").body
        if call.args:
            raise AssertionError(f"inputs must be written as name = value: {inp}")
        kwargs = {kw.arg: ast.literal_eval(kw.value) for kw in call.keywords}
        tests.append((kwargs, ast.literal_eval(exp)))
    return tests


def loop_tests(loop_path):
    return loop_tests_text(open(loop_path, encoding="utf-8").read())


# ------------------------------------------------------------------ running
BASE_NS = {"List": List, "Optional": Optional, "Dict": Dict, "Tuple": Tuple, "Set": Set,
           "ListNode": ListNode, "TreeNode": TreeNode}


def load(code, name, cls, extra=None):
    ns = dict(BASE_NS, **(extra or {}), __name__="solution_" + re.sub(r"\W", "_", name))
    exec(compile(code, name, "exec"), ns)
    if cls not in ns:
        raise AssertionError(f"'{name}' does not define class {cls}")
    return ns[cls]


def _short(x, n=300):
    s = repr(x)
    return s if len(s) <= n else s[:n] + f"... ({len(s)} chars)"


def run(spec_file, *, method=None, cls="Solution", gen, edge=(), big=None, n=400, call=None, norm=None,
        validate=None, from_loop=None, design=False, limit=1.5, seed=None, ns=None):
    here = os.path.dirname(os.path.abspath(spec_file))
    pid = os.path.basename(here)
    t_start = time.perf_counter()
    apps = approaches(os.path.join(here, "solutions.md"))
    tests = loop_tests(os.path.join(here, "loop.md"))
    if n < MIN_RANDOM:
        raise AssertionError(f"{pid}: at least {MIN_RANDOM} random inputs are required")
    klass = {name: load(code, f"{pid}/solutions.md:{name}", cls, ns) for name, code in apps}
    names = [a for a, _ in apps]
    brute = names[0]
    norm = norm or (lambda x: x)

    def invoke(name, args, fresh=False):
        K = klass[name]
        a = args if fresh else copy.deepcopy(args)
        if design:
            obj, outs = None, []
            for op, opargs in a:
                if op == cls:
                    obj = K(*opargs)
                    outs.append(None)
                else:
                    outs.append(getattr(obj, op)(*opargs))
            return outs
        obj = K()
        return call(obj, a) if call else getattr(obj, method)(*a)

    def agree(args, out, ref):
        if validate:
            return bool(validate(args, out, ref))
        return norm(out) == norm(ref)

    fails = []

    def fail(kind, name, args, got, want):
        fails.append(f"{kind}: {name} on {_short(args)} gave {_short(got)}, expected {_short(want)}")

    # 1. loop.md's adversarial tests, against every approach including the brute force
    if from_loop is None:
        if design:
            def from_loop(kw):
                return [(op, list(a)) for op, a in zip(kw["ops"], kw["args"])]
        else:
            params = [p for p in inspect.signature(getattr(klass[brute], method)).parameters if p != "self"]

            def from_loop(kw):
                missing = set(params) - set(kw)
                if missing:
                    raise AssertionError(f"loop.md test is missing {sorted(missing)}: {kw}")
                return tuple(kw[p] for p in params)
    if not 4 <= len(tests) <= 6:
        fails.append(f"loop.md: step 7 has {len(tests)} tests (4 to 6 required)")
    for kw, exp in tests:
        args = from_loop(kw)
        for name in names:
            try:
                got = invoke(name, args)
            except Exception as e:
                fail("loop test raised", name, args, f"{type(e).__name__}: {e}", exp); continue
            if not agree(args, got, exp):
                fail("loop test", name, args, got, exp)

    # 2. hand-picked edge cases and random small inputs, every approach against the brute force
    rng = random.Random(seed if seed is not None else zlib.crc32(pid.encode()))
    cases = [("edge", a) for a in edge] + [("random", gen(rng)) for _ in range(n)]
    for kind, args in cases:
        try:
            ref = invoke(brute, args)
        except Exception as e:
            fails.append(f"{kind}: brute force raised {type(e).__name__}: {e} on {_short(args)}"); continue
        for name in names[1:]:
            try:
                got = invoke(name, args)
            except Exception as e:
                fail(kind + " raised", name, args, f"{type(e).__name__}: {e}", ref); continue
            if not agree(args, got, ref):
                fail(kind, name, args, got, ref)
        if len(fails) > 12:
            break

    # 3. timing at the maximum constraint size (not the brute force); the approaches must agree there too
    times = {}
    if big is not None and not fails:
        for bi, args in enumerate(big()):
            outs = {}
            for name in names[1:]:
                a = copy.deepcopy(args)                  # copied before the clock starts
                t0 = time.perf_counter()
                try:
                    outs[name] = invoke(name, a, fresh=True)
                except Exception as e:
                    fails.append(f"big #{bi + 1}: {name} raised {type(e).__name__}: {e}"); continue
                dt = time.perf_counter() - t0
                times[name] = max(times.get(name, 0.0), dt)
                if dt > limit:
                    fails.append(f"big #{bi + 1}: {name} took {dt:.2f} s (limit {limit} s)")
            first = next(iter(outs), None)
            for name in list(outs)[1:]:
                if not agree(args, outs[name], outs[first]):
                    fails.append(f"big #{bi + 1}: {name} disagrees with {first}")

    total = len(tests) * len(names) + len(cases) * (len(names) - 1)
    tline = ", ".join(f"{k.split(':', 1)[-1].strip()} {v * 1000:.0f} ms" for k, v in times.items()) or "not timed"
    status = "OK" if not fails else "FAIL"
    print(f"{status} {pid}: brute + {len(names) - 1} approaches; {len(tests)} loop tests, {len(edge)} edge, {n} random "
          f"({total} comparisons); max size: {tline}; {time.perf_counter() - t_start:.1f} s")
    for f in fails[:12]:
        print("   ", f)
    if fails:
        sys.exit(1)


__all__ = ["run", "ListNode", "TreeNode", "linked", "linked_vals", "tree", "tree_vals", "rand_tree_vals",
           "chain_tree_vals", "rand_bst_vals", "List", "Optional", "approaches", "loop_tests", "loop_tests_text", "md_sections", "python_blocks"]
