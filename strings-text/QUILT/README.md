# QUILT — Little Quilt (SPOJ)

<https://www.spoj.com/problems/QUILT/>

## Problem

Evaluate Little Quilt expressions. The grammar is:

```
<QUILT> ::= A | B | turn(<QUILT>) | sew(<QUILT>,<QUILT>)
```

`A` and `B` are 2×2 primitive quilts. `turn(x)` rotates `x` 90 degrees clockwise. `sew(x,y)` places `x` to the left of `y`; both must have the same height or an error is raised. Each input expression ends with `;`. Print `Quilt i:` then the quilt matrix, or `error` on failure.

| Primitive | Matrix | turn | turn² | turn³ |
|---|---|---|---|---|
| A | `//` `/ +` | `\\` `+ \` | `+/` `//` | `\+` `\\` |
| B | `--` `--` | `||` `||` | `--` `--` | `||` `||` |

| Item | Bound |
|---|---|
| Quilt size | grows with expression depth |
| Judge limit | 1000 ms, 1536 MB |

## Idea

Store each quilt as a list of (x, y, char) triples with a width and a height. A primitive is a 2×2 tuple list. `turn` swaps height and width, then maps each point (x, y) → (y, new_height − 1 − x) and swaps / with \ and - with | (xor 1 on the char table index). `sew` copies the right quilt's points shifted by the left quilt's width; reject on height mismatch. Parse the expression into skeleton tokens (A, B, S, T) in prefix order and evaluate recursively.

## Why It Works

1. The (x, y, char) representation is sparse — no rectangular buffers to resize on every turn.
2. `turn` maps each point exactly once with a closed-form coordinate transform, costing O(points).
3. `sew` joins two quilts in O(points) by offsetting one set of coordinates.
4. Char transformation via `ch ^= 1` symmetrically swaps the paired characters (/↔\\, -↔|) on every turn.
5. Prefix-notation parsing matches the BNF grammar directly: `S` needs two children, `T` needs one, `A`/`B` are leaves.

| Term | Meaning |
|---|---|
| `scanPos` | current position in the raw input |
| `skeleton` | extracted tokens A, B, S, T from an expression |
| `vs` | list of (x, y, char) points in the quilt |
| `h`, `w` | quilt dimensions |

A traced run of `turn(sew(A, turn(A)))`:

```
A = [(0,0,/),(0,1,/),(1,0,/),(1,1,+)]  (2×2)
turn(A) = [(0,0,\),(0,1,\),(1,0,+),(1,1,\)]  (2×2)
sew(A, turn(A)) = 4 points from A + 4 shifted by w=2  (2×4)
  row0: / / \ \
  row1: / + + \
turn(result) → 8 points in 4×2 grid
  row0: \ \
  row1: + \
  row2: + /
  row3: / /
```

## Code

**Sparse quilt points.** One list of triples, one turn with coordinate transform and char xor.

```nim
proc turn(q: var Quilt) =
  swap(q.h, q.w)
  for i in 0..<q.vs.len:
    swap(q.vs[i].x, q.vs[i].y)
    q.vs[i].y = q.w - q.vs[i].y - 1
    let idx = chTab.find(q.vs[i].ch)
    q.vs[i].ch = chTab[idx xor 1]

proc sew(q1: var Quilt; q2: Quilt): bool =
  if q1.h != q2.h: return false
  for p in q2.vs:
    q1.vs.add (p.x, p.y + q1.w, p.ch)
  q1.w += q2.w
  return true
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Parse and evaluate | O(points × turns) = O(quilt area × expression depth) | O(quilt points) |
| Print | O(quilt area) | one output buffer |

| Measure | Big O |
|---|---|
| Time | O(output area + input length) |
| Space | O(input bytes + maximum quilt points) |