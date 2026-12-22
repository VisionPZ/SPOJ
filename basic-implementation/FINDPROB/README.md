# FINDPROB — Find New SPOJ Problems (SPOJ)

<https://www.spoj.com/problems/FINDPROB/>

## Problem

You receive the HTML source of your SPOJ account page, a competitor count `C`, and the HTML source of `C` competitor pages. Output every problem code that at least one competitor solved and you have not yet attempted.

Sort the output by the number of competitors who solved each problem (highest first), then alphabetically to break ties.

The judge statement references preview example pages that are absent from the local metadata. This kit models the classic SPOJ account page markup with `/status/CODE,user/` links and `of solved`, `todo list`, and `unsolved ` headings.

The bounds from the statement:

| Item | Bound |
|---|---|
| Competitors | `C < 100` |
| Source limit | `512 B` |
| Time limit | `0.100 s` |
| Memory limit | `1536 MB` |

The 512-byte source cap drives the compact single-file Python design.

The sample input:

```
<!DOCTYPE HTML>
<html><head><title>alice</title></head><body>
<b>List of solved classical problems:</b><table class="problems">
<tr><td><a href="/status/TEST,alice/">TEST</a></td><td><a href="/status/PRIME1,alice/">PRIME1</a></td></tr>
</table>
<b>TODO list of classical problems:</b><table class="problems">
<tr><td><a href="/status/COINS,alice/">COINS</a></td></tr>
</table>
</body></html>
3
<!DOCTYPE HTML>
<html><head><title>bob</title></head><body>
<b>List of solved classical problems:</b><table class="problems">
<tr><td><a href="/status/TEST,bob/">TEST</a></td><td><a href="/status/FCTRL,bob/">FCTRL</a></td><td><a href="/status/ADDREV,bob/">ADDREV</a></td><td><a href="/status/COINS,bob/">COINS</a></td></tr>
</table>
<b>TODO list of classical problems:</b><table class="problems">
<tr><td><a href="/status/ONP,bob/">ONP</a></td></tr>
</table>
<b>List of solved challenge problems:</b><table class="problems">
<tr><td><a href="/status/SIZECON,bob/">SIZECON</a></td></tr>
</table>
</body></html>
<!DOCTYPE HTML>
<html><head><title>carol</title></head><body>
<b>List of solved classical problems:</b><table class="problems">
<tr><td><a href="/status/PRIME1,carol/">PRIME1</a></td><td><a href="/status/ADDREV,carol/">ADDREV</a></td><td><a href="/status/EDIST,carol/">EDIST</a></td></tr>
</table>
<b>List of unsolved problems:</b><table class="problems">
<tr><td><a href="/status/ACODE,carol/">ACODE</a></td></tr>
</table>
</body></html>
<!DOCTYPE HTML>
<html><head><title>dave</title></head><body>
<b>List of solved classical problems:</b><table class="problems">
<tr><td><a href="/status/ADDREV,dave/">ADDREV</a></td><td><a href="/status/EDIST,dave/">EDIST</a></td><td><a href="/status/SIZECON,dave/">SIZECON</a></td><td><a href="/status/FCTRL,dave/">FCTRL</a></td></tr>
</table>
<b>List of solved challenge problems:</b><table class="problems">
<tr><td><a href="/status/SIZECON,dave/">SIZECON</a></td></tr>
</table>
</body></html>
```

The sample output:

```
ADDREV
EDIST
FCTRL
SIZECON
```

## Idea

Think of crossing off your own titles from a master checklist, then tallying how many friends finished each remaining item. The program scans each HTML page once in place using byte offsets from a lowercased shadow copy.

Every problem link on a SPOJ account page has the shape `/status/CODE,user/`. For your page, every match joins an exclusion set `m`. For each competitor page, only matches between an `of solved` heading and the next `todo list` or `unsolved ` heading enter a per-page set `d`.

Collecting `d` before updating the global dictionary `c` counts each competitor at most once per problem. Scanning by index range avoids building DOM trees or splitting megabytes of HTML with regular expressions.

One linear pass per page handles large HTML inputs well inside the tight source and time caps.

## Why It Works

Four invariants guarantee exact counts and tie-breaking.

1. Matching `/status/([A-Z0-9_]+),` with a trailing comma accepts problem links while skipping plain `/status/user/` links.
2. Searching `of solved`, `todo list`, and `unsolved ` in the lowercased copy `l` handles mixed case and avoids matching codes named `TODO` or `UNSOLVED`.
3. Building a fresh set `d` for each competitor ensures duplicate solved links count once per user.
4. Sorting keys by `(-c[k], k)` places higher counts first and breaks ties in ascending lexicographic order.

The main variables in the program:

| Term | Meaning |
|---|---|
| `s`, `l` | Full raw input and its lowercased copy |
| `f` | Bound `l.find` method for fast index scans |
| `F` | Compiled `findall` extracting `[A-Z0-9_]+` codes |
| `e` | Current closing `</html>` index |
| `m` | Set of all problem codes attempted on page 0 |
| `d` | Set of solved codes collected for one competitor |
| `c` | Dictionary mapping each new code to its solver count |

Each variable plays one narrow role across the single pass.

A script-generated trace on the sample input:

```
Page 0 (alice) attempted: ['COINS', 'PRIME1', 'TEST']
Competitor count: 3
Page 1 solved=['ADDREV', 'COINS', 'FCTRL', 'SIZECON', 'TEST'] fresh=['ADDREV', 'FCTRL', 'SIZECON']
Page 2 solved=['ADDREV', 'EDIST', 'PRIME1'] fresh=['ADDREV', 'EDIST']
Page 3 solved=['ADDREV', 'EDIST', 'FCTRL', 'SIZECON'] fresh=['ADDREV', 'EDIST', 'FCTRL', 'SIZECON']
Final counts: [('ADDREV', 3), ('EDIST', 2), ('FCTRL', 2), ('SIZECON', 2)]
```

`COINS` stays excluded because Alice has it in her TODO list, and `SIZECON` counts once for Dave despite two links.

## Code

**Setup and page-0 exclusion.** Reads all input, builds the lowercased search copy, compiles the link matcher, and records your attempted codes.

```python
import re,sys
s=sys.stdin.read();l=s.lower();f=l.find
F=re.compile(r"/status/([A-Z0-9_]+),").findall
e=f("</html>");m={*F(s,0,max(e,0))};c={};x=f("<",e+7)
```

`max(e,0)` protects empty input when `f("</html>")` returns `-1`. Passing `(s, 0, ...)` to `findall` scans without slicing a copy of `s`. Reading `x = f("<", e+7)` locates the end of the competitor count integer in constant extra memory.

**Competitor scan and deduplication.** Parses `C`, steps through each competitor page, slices only solved sections, and increments unique fresh codes.

```python
for _ in range(e>=0 and int(s[e+7:x if x>0 else None])):
 b=e+7;e=f("</html>",b)
 if e<0:e=len(s)
 d=set()
 while 1:
  b=f("of solved",b,e)
  if b<0:break
  z=min(t for t in(e,f("todo list",b,e),f("unsolved ",b,e))if t>0)
  d|={*F(s,b,z)};b=z
 for w in d-m:c[w]=c.get(w,0)+1
```

If a page omits its closing tag, `e` clamps to `len(s)`. Filtering `t > 0` discards `-1` misses when a page lacks `todo list` or `unsolved ` headings. Updating `d` before iterating `d - m` prevents duplicate links on one page from inflating a code's count.

**Ranked output.** Sorts remaining codes by descending count, then ascending alphabetical order, and prints one code per line.

```python
for w in sorted(c,key=lambda k:(-c[k],k)):print(w)
```

The tuple key `(-c[k], k)` guarantees numeric count sorting rather than string sorting, with exact lexicographic tie-breaking.

## Complexity

Let `N` be total input bytes, `K` be distinct discovered problem codes, and `L` be average code length.

| Phase | Time | Space |
|---|---|---|
| Input read and lowercase | `O(N)` | `O(N)` |
| Section and regex scan | `O(N)` | `O(K * L)` |
| Sort and output | `O(K log K * L)` | `O(K * L)` |

Every byte of input is scanned at most a constant number of times.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(N + K log K * L)` |
| Space | `O(N + K * L)` |

A DOM parser or repeated regex split over all pages multiplies allocations and constant factors, while direct offset scanning keeps runtime linear in input size.
