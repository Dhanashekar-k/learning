"""Run every ```python block of a Markdown file in a fresh interpreter.

Usage: python3 check_md_python.py FILE.md PYTHON [PYTHON ...]   (e.g. sources/dsa/gaps/python-fluency/part01.md python3.14)
A block whose first line is '# needs: 3.14' runs only on interpreters >= 3.14.
A block whose first line is '# no-run' is skipped (none should need it).
Exit status 1 if any block fails, prints the heading above each failure.
"""
import re, subprocess, sys, tempfile, os

md_path, pys = sys.argv[1], sys.argv[2:]
text = open(md_path, encoding="utf-8").read()
blocks, heading = [], ""
lines = text.split("\n")
i = 0
while i < len(lines):
    ln = lines[i]
    if ln.startswith("#") and not ln.startswith("#!"):
        heading = ln
    if ln.strip() == "```python":
        j = i + 1
        body = []
        while lines[j].strip() != "```":
            body.append(lines[j]); j += 1
        blocks.append((heading, i + 1, "\n".join(body)))
        i = j
    i += 1

fails = 0
skipped = 0
for py in pys:
    ver = subprocess.run([py, "-c", "import sys;print(sys.version_info[:2])"], capture_output=True, text=True).stdout.strip()
    vt = eval(ver)
    ran = 0
    for h, lineno, code in blocks:
        first = code.split("\n", 1)[0].strip()
        if first == "# no-run":
            skipped += 1; continue
        if "pypy" in py and "pypy" not in first:
            continue                              # PyPy runs only the blocks marked for it
        m = re.match(r"# needs: (\d+)\.(\d+)", first)
        if m and vt < (int(m.group(1)), int(m.group(2))):
            continue
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "block.py")
            open(f, "w").write(code)
            r = subprocess.run([py, "-I", "-W", "error::SyntaxWarning", f], capture_output=True, text=True, timeout=60, cwd=d)
        ran += 1
        if r.returncode != 0:
            fails += 1
            print(f"FAIL [{ver}] line {lineno} under {h}\n{r.stderr[-1500:]}\n")
    print(f"{py} {ver}: ran {ran} of {len(blocks)} blocks")
print("blocks:", len(blocks), "fails:", fails, "no-run:", skipped)
sys.exit(1 if fails else 0)
