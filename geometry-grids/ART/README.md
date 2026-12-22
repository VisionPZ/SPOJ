# ART — Artisticity (SPOJ)

https://www.spoj.com/problems/ART/

## Problem

Given several small colored letter grids called themes, build one rectangular painting of lowercase letters with as few squares as possible. Every theme must appear inside the painting as one unbroken subgrid, unchanged or rotated by 90, 180, or 270 degrees.

Input starts with `t`, the number of test cases. Each case gives `k`, the theme count, followed by `k` blocks. Each block starts with `ni` and `mi` and then `ni` rows of `mi` lowercase letters.

Output one painting per case starting with integers `p` and `q` satisfying `1 <= p * q <= Xi * Xi * k`. Here `Xi` is the largest `ni` or `mi` in that case. Then print `p` rows of `q` lowercase letters.

The table below lists the input bounds and judge limits.

| Parameter | Bound |
| :--- | :--- |
| Test cases `t` | `t <= 10` |
| Themes per case `k` | `1 <= k <= 20` |
| Theme dimensions `ni, mi` | `1 <= ni, mi <= 20` |
| Painting area `p * q` | `1 <= p * q <= Xi * Xi * k` |
| Alphabet | lowercase `'a'` through `'z'` |
| Time / Memory / Source | 10 s / 1536 MB / 50000 B |

Takeaway: the judge scores each valid painting by `p * q / (Xi * Xi * k)`, and smaller area yields a lower score.

Sample input:

```text
1
3
2 2
ab
cd
2 1
d
c
1 3
cca
```

Sample output:

```text
2 3
bdd
acc
```

## Idea

Think of overlapping transparent stencils on one corkboard so matching painted squares share the same spot. First, drop duplicate rotations and any theme that already hides inside a larger theme. Then combine multi-start greedy insertion, overlapping cluster packing, border ruin-and-recreate search, and fixed-rectangle conflict repair.

Each placement check scans the rarest colors first and stops at the first mismatch. That keeps most checks to one or two cell lookups instead of scanning a whole grid.

A naive side-by-side layout ignores every overlap and always pays the full `Xi * Xi * k` strip cost. Takeaway: removing hidden themes and overlapping compatible edges cuts area far below a plain strip layout.

## Why It Works

1. Rotating a theme by 90-degree steps produces at most four distinct grids. Keeping only unique rotations avoids duplicate work for symmetric themes.
2. If theme `A` appears inside any rotation of theme `B`, every painting holding `B` also holds `A`. Removing `A` is an exact reduction that never worsens the best possible area.
3. For each color `c`, a valid painting must contain at least the largest count of `c` seen in any single theme. Summing those maxima gives a sound lower bound on `p * q`.
4. Placing themes side by side with height at most `Xi` guarantees `p * q <= Xi * Xi * k`. That baseline ensures the program always outputs a legal painting.
5. In fixed-rectangle repair, each cell tracks `totalCount` and `maxCount`, the largest single-color count at that cell. Zero total conflicts means every covered cell agrees on one color.
6. Any uncovered cell inside the final bounding box can hold `'a'` without breaking any placed theme.

The table below lists each term used in the bounds and conflict score.

| Term | Meaning |
| :--- | :--- |
| `Xi` | Largest row or column count across all themes in one case |
| `maxAllowed` | Legal area ceiling `Xi * Xi * k` |
| `lowerBound` | Max of single-theme area, `minShort * minLong`, and color sum bound |
| `conflicts` | Sum of `softTotal[cell] - softMax[cell]` across the target rectangle |
| `ov` | Count of already-filled cells matched by a candidate placement |

Takeaway: the lower bound lets the solver stop early when a painting is provably optimal.

Worked example on the sample (`Xi = 3`, `k = 3`, `maxAllowed = 27`):

- Theme 0 (`2x2`) rotations are `ab/cd`, `ca/db`, `dc/ba`, and `bd/ac`.
- Theme 1 (`2x1`, `d/c`) matches the right column of theme 0 rotated 270 degrees (`bd/ac`). Theme 1 is removed.
- Theme 2 (`1x3`, `cca`) has four rotations, including `acc` (180 degrees).
- Overlapping `bd/ac` with `acc` on row 1 gives `bdd/acc` with dimensions `2 x 3` and area `6`.
- Every theme appears inside `bdd/acc`: theme 0 at 270 degrees, theme 1 at 0 degrees, and theme 2 at 180 degrees.
- Area `6` equals `minShort * minLong = 2 * 3`, so `6` is optimal with score `6 / 27 = 0.2222`.

## Code

Check subsumption by testing one rotation of the smaller theme against every rotation of the larger theme.

```nim
proc containsRotation(outer, inner: Rotation): bool =
  if inner.rows > outer.rows or inner.cols > outer.cols: return false
  for baseR in 0 .. (outer.rows - inner.rows):
    for baseC in 0 .. (outer.cols - inner.cols):
      var matched = true
      for dr in 0 ..< inner.rows:
        let outOff = (baseR + dr) * outer.cols + baseC
        let inOff = dr * inner.cols
        for dc in 0 ..< inner.cols:
          if outer.cells[outOff + dc] != inner.cells[inOff + dc]:
            matched = false; break
        if not matched: break
      if matched: return true
  false

proc themeSubsumedBy(smallTheme, bigTheme: Theme): bool =
  for outer in bigTheme.rots:
    if containsRotation(outer, smallTheme.rots[0]): return true
  false
```

Role: exact theme pruning. Checking one rotation of `smallTheme` against all rotations of `bigTheme` covers every angle, stopping on the first mismatch. Cost: `O(R^2 * C^2)` worst case for `R, C <= 20`.

Order each rotation's lookup cells so rare colors and outer corners fail first.

```nim
proc buildChecks(rot: var Rotation, globalFreq: array[alphabetSize, int], localFreq: array[alphabetSize, int16]) =
  let total = rot.rows * rot.cols
  rot.checks = newSeq[CheckCell](total)
  var prios = newSeq[int](total)
  var pos = 0
  for row in 0 ..< rot.rows:
    for col in 0 ..< rot.cols:
      let color = rot.cells[row * rot.cols + col]
      let dist = abs(2 * row - rot.rows + 1) + abs(2 * col - rot.cols + 1)
      rot.checks[pos] = CheckCell(rowOff: int16(row), colOff: int16(col), color: color)
      prios[pos] = localFreq[color].int * 100000 + globalFreq[color] * 100 - dist
      inc pos
  for idx in 1 ..< total:
    let cell = rot.checks[idx]
    let prio = prios[idx]
    var shift = idx - 1
    while shift >= 0 and prios[shift] > prio:
      rot.checks[shift + 1] = rot.checks[shift]
      prios[shift + 1] = prios[shift]
      dec shift
    rot.checks[shift + 1] = cell
    prios[shift + 1] = prio
```

Role: fail-fast cell ordering. Rare colors and corner cells sort first so near-matching grids fail quickly. Cost: `O(A^2)` per rotation where `A <= 400`.

Evaluate candidate placements against the current bounding box and prune before reading any canvas cell.

```nim
proc bestFit(theme: Theme, minR, maxR, minC, maxC, areaCap, tieMode: int, stopFull: bool): tuple[ok: bool, rotIdx, row, col, area, perim, ov: int] =
  let curArea = (maxR - minR + 1) * (maxC - minC + 1)
  let curWidth = maxC - minC + 1
  var bestArea = areaCap + 1
  var bestPerim = 100000000
  var bestOv = -1
  var bestRot = 0; var bestR = 0; var bestC = 0; var found = false
  for rotIdx, rot in theme.rots:
    let total = rot.rows * rot.cols
    for candR in (minR - rot.rows) .. (maxR + 1):
      if candR < 0 or candR + rot.rows > maxCanvasSide: continue
      let nextH = max(maxR, candR + rot.rows - 1) - min(minR, candR) + 1
      if nextH * curWidth > bestArea: continue
      for candC in (minC - rot.cols) .. (maxC + 1):
        if candC < 0 or candC + rot.cols > maxCanvasSide: continue
        let nextW = max(maxC, candC + rot.cols - 1) - min(minC, candC) + 1
        let nextArea = nextH * nextW
        if nextArea > bestArea: continue
        let nextPerim = nextH + nextW
        if nextArea == bestArea:
          if tieMode == 0 and nextPerim > bestPerim: continue
          if tieMode == 1 and total <= bestOv: continue
        let ov = overlapOnCanvas(rot, candR, candC)
        if ov < 0: continue
        var take = not found or nextArea < bestArea
        if not take and nextArea == bestArea:
          take = if tieMode == 0: (nextPerim < bestPerim or (nextPerim == bestPerim and ov > bestOv))
                 else: (ov > bestOv or (ov == bestOv and nextPerim < bestPerim))
        if take:
          found = true; bestArea = nextArea; bestPerim = nextPerim; bestOv = ov
          bestRot = rotIdx; bestR = candR; bestC = candC
          if stopFull and bestArea == curArea and bestOv == total:
            return (true, bestRot, bestR, bestC, bestArea, bestPerim, bestOv)
  (found, bestRot, bestR, bestC, bestArea, bestPerim, bestOv)
```

Role: core placement search. Bounding-box pruning skips oversized positions, and zero-expansion full overlaps return immediately. Cost: `O((H + h) * (W + w))` positions times early-exit lookup cost.

Track soft conflicts incrementally when squeezing a solution into a smaller fixed rectangle.

```nim
proc softPlace(rot: Rotation, topR, leftC, width: int, conflicts: var int) =
  for dr in 0 ..< rot.rows:
    let base = (topR + dr) * width + leftC
    let src = dr * rot.cols
    for dc in 0 ..< rot.cols:
      let cell = base + dc
      let pos = cell * alphabetSize + int(rot.cells[src + dc])
      let cnt = softColor[pos] + 1'i16
      softColor[pos] = cnt
      softTotal[cell] = softTotal[cell] + 1'i16
      if cnt > softMax[cell]: softMax[cell] = cnt
      else: inc conflicts
```

Role: incremental conflict counter. Updating `softMax[cell]` keeps `conflicts` exact, and zero conflicts means every covered cell agrees. Cost: `O(h * w)` per theme move.

## Complexity

The table below lists time and space per phase for one case. Let `k` be the theme count, `X` the max side, and `A <= k * X^2`.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Rotation dedup and subsumption | `O(k^2 * X^4)` | `O(k * X^2)` |
| Strip, shelf, and greedy multi-start | `O(S * k * A * X^2)` worst case (early exit) | `O(canvasSide^2)` |
| Cluster packing | `O(k^2 * A * X^2)` worst case (early exit) | `O(canvasSide^2)` |
| Border ruin-and-recreate (LNS) | `O(I * A * X^2)` worst case (early exit) | `O(canvasSide^2)` |
| Fixed-rectangle conflict repair | `O(R * M * K_s * X^2)` bounded | `O(26 * maxSoftArea)` |
| Small exact backtracking (`k <= 6`) | bounded by 180,000 nodes | `O(128)` |
| Total per case | deterministic fixed budgets | ~2.2 MB reused buffers |

Here `S`, `I`, `R`, `M`, and `K_s` are small fixed iteration caps. Buffers are allocated once outside the testcase loop and cleared only on touched regions.

A naive exhaustive search over all placements and rotations grows exponentially in `k` and times out even for small inputs. Takeaway: reused buffers, fail-fast checks, and bounded deterministic search keep both time and memory well inside the judge limits.
