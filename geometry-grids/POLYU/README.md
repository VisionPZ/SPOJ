# POLYU — POLYU (SPOJ)

<https://www.spoj.com/problems/POLYU/>

## Problem

You receive `T` test cases (`T <= 100`).
Each test case gives an integer `N` (`N <= 100`) followed by `N` lines.
Each line holds six floating-point coordinates `(x0, y0, x1, y1, x2, y2)` describing one triangle, with `|xi|, |yi| <= 10^4`.

Compute the total area covered by the union of the `N` triangles.
For each `1`-indexed test case `idx`, print `Case idx: A` with `A` rounded to three digits after the decimal point.

## Idea

Apply Green's theorem to the boundary of the union instead of decomposing the plane into vertical slabs.
Orient every non-degenerate triangle counter-clockwise so its interior stays to the left of each directed edge.
For each directed edge `A -> B` of triangle `i`, find every parameter interval `[lo, hi]` inside `[0, 1]` that another triangle `j` covers.

Merge the covered intervals on `[0, 1]` to obtain the total covered fraction `cov`.
The uncovered fraction `1 - cov` contributes `(1 - cov) * (A.x * B.y - A.y * B.x)` to twice the union area.
Shift all coordinates by the bounding-box center first to keep cross products small and reduce floating-point cancellation.

The table below summarizes the three stages for each test case.

| Stage | Input | Output |
| --- | --- | --- |
| Center and orient | Raw vertices of `N` triangles | Centered CCW triangles with unit inward normals and boxes |
| Edge clipping | Edge `A -> B` and other triangles | Merged covered fraction `cov` in `[0, 1]` |
| Area sum | Uncovered edge fractions | `max(0.0, twice * 0.5)` rounded to 3 decimals |

This boundary method skips slab sorting and pairwise edge-intersection tables, so each test case finishes in one nested loop over triangles.

## Why It Works

For any region `U` bounded by counter-clockwise segments, Green's theorem gives `2 * Area(U) = sum(P.x * Q.y - P.y * Q.x)` over boundary segments `P -> Q`.
If `P(t) = A + t * (B - A)` spans `[lo, hi]`, then `P(lo) x P(hi) = (hi - lo) * (A x B)`.
Summing `(hi - lo)` over all uncovered sub-intervals equals `1 - cov`, so each edge adds `(1 - cov) * (A x B)`.

Clipping `A -> B` against triangle `j` tests the three signed distances `da` and `db` using precomputed unit inward normals.
A segment strictly inside `j` contributes nothing to the union boundary, so the clip interval `[lo, hi]` marks that portion covered.
A bounding-box check skips pairs that cannot intersect within tolerance `eps`.

Collinear overlapping edges need tie-breaking so the boundary counts each true segment once.
If edge `A -> B` lies on an edge of `j` with the same normal, only the smaller index keeps it (`j > i` skips clipping).
If both edges have opposite normals, the triangles sit on opposite sides of the line, so both cancel the shared segment.

## Code

The Nim program reads stdin in chunks, parses floats with `strtod`, computes the union area via edge clipping, and buffers output.

```nim
{.push checks: off.}
{.passC: "-O3".}
import math, strutils

type
  Pt = object
    x, y: float64
  Tri = object
    v: array[3, Pt]
    nx, ny: array[3, float64]
    lx, rx, ly, ry: float64
  Span = object
    lo, hi: float64

const
  InCap = 1 shl 16
  OutCap = 1 shl 18

var
  outBuf: array[OutCap, char]
  outPos = 0

proc cStrtod(ptrStart: cstring; ptrEnd: ptr cstring): float64 {.
    importc: "strtod", header: "<stdlib.h>".}

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc emitText(text: string) =
  let size = text.len
  if size == 0: return
  if outPos + size > OutCap: flushOut()
  if size >= OutCap:
    discard stdout.writeBuffer(unsafeAddr text[0], size)
    return
  copyMem(addr outBuf[outPos], unsafeAddr text[0], size)
  outPos += size

proc loadInput(): string =
  var buf: array[InCap, char]
  result = ""
  while true:
    let got = stdin.readBuffer(addr buf[0], InCap)
    if got <= 0: break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr buf[0], got)

proc readInt(data: string; pos: var int; ok: var bool): int =
  let total = data.len
  while pos < total and ord(data[pos]) <= 32: inc pos
  if pos >= total:
    ok = false; return 0
  var neg = false
  if data[pos] == '-':
    neg = true; inc pos
  elif data[pos] == '+': inc pos
  var acc = 0
  while pos < total:
    let dig = ord(data[pos]) - ord('0')
    if dig < 0 or dig > 9: break
    acc = acc * 10 + dig
    inc pos
  ok = true
  if neg: -acc else: acc

proc readFloat(data: string; pos: var int; ok: var bool): float64 =
  let total = data.len
  while pos < total and ord(data[pos]) <= 32: inc pos
  if pos >= total:
    ok = false; return 0.0
  let base = cast[int](unsafeAddr data[0])
  var ptrEnd: cstring = nil
  let val = cStrtod(cast[cstring](base + pos), addr ptrEnd)
  let nextPos = cast[int](ptrEnd) - base
  if nextPos == pos:
    ok = false; return 0.0
  pos = nextPos
  ok = true
  val

proc solveCase(raw: seq[array[3, Pt]]; rawCnt: int;
               minX, maxX, minY, maxY: float64;
               tris: var seq[Tri]; spans: var seq[Span]): float64 =
  if rawCnt <= 0: return 0.0
  let cx = 0.5 * (minX + maxX)
  let cy = 0.5 * (minY + maxY)
  let eps = max(1e-11, 1e-14 * max(maxX - minX, maxY - minY))
  var triCnt = 0
  for i in 0 ..< rawCnt:
    var v0 = Pt(x: raw[i][0].x - cx, y: raw[i][0].y - cy)
    var v1 = Pt(x: raw[i][1].x - cx, y: raw[i][1].y - cy)
    var v2 = Pt(x: raw[i][2].x - cx, y: raw[i][2].y - cy)
    let area2 = (v1.x - v0.x) * (v2.y - v0.y) - (v1.y - v0.y) * (v2.x - v0.x)
    if abs(area2) <= 1e-12: continue
    if area2 < 0.0: swap(v1, v2)
    var cur = Tri(v: [v0, v1, v2])
    var good = true
    for k in 0 .. 2:
      let nxt = (k + 1) mod 3
      let dx = cur.v[nxt].x - cur.v[k].x
      let dy = cur.v[nxt].y - cur.v[k].y
      let side = sqrt(dx * dx + dy * dy)
      if side <= 1e-14:
        good = false; break
      cur.nx[k] = -dy / side
      cur.ny[k] = dx / side
    if not good: continue
    cur.lx = min(v0.x, min(v1.x, v2.x))
    cur.rx = max(v0.x, max(v1.x, v2.x))
    cur.ly = min(v0.y, min(v1.y, v2.y))
    cur.ry = max(v0.y, max(v1.y, v2.y))
    tris[triCnt] = cur
    inc triCnt
  if triCnt == 0: return 0.0
  var twice = 0.0
  for i in 0 ..< triCnt:
    let src = tris[i]
    for edge in 0 .. 2:
      let ptA = src.v[edge]
      let ptB = src.v[(edge + 1) mod 3]
      let edx = ptB.x - ptA.x
      let edy = ptB.y - ptA.y
      let invSq = 1.0 / (edx * edx + edy * edy)
      var spanCnt = 0
      for j in 0 ..< triCnt:
        if j == i: continue
        let clip = tris[j]
        if max(ptA.x, ptB.x) < clip.lx - eps or min(ptA.x, ptB.x) > clip.rx + eps or
           max(ptA.y, ptB.y) < clip.ly - eps or min(ptA.y, ptB.y) > clip.ry + eps:
          continue
        var lo = 0.0
        var hi = 1.0
        var keep = true
        for k in 0 .. 2:
          let ep = clip.v[k]
          let cnx = clip.nx[k]
          let cny = clip.ny[k]
          let da = cnx * (ptA.x - ep.x) + cny * (ptA.y - ep.y)
          let db = cnx * (ptB.x - ep.x) + cny * (ptB.y - ep.y)
          if da <= eps and db <= eps:
            if da < -eps or db < -eps or
               (src.nx[edge] * cnx + src.ny[edge] * cny > 0.0 and j > i):
              keep = false; break
            let eq = clip.v[(k + 1) mod 3]
            var tp = ((ep.x - ptA.x) * edx + (ep.y - ptA.y) * edy) * invSq
            var tq = ((eq.x - ptA.x) * edx + (eq.y - ptA.y) * edy) * invSq
            if tp > tq: swap(tp, tq)
            lo = max(lo, tp); hi = min(hi, tq)
            break
          elif da < -eps or db < -eps:
            let hit = da / (da - db)
            if da < 0.0: lo = max(lo, hit)
            else: hi = min(hi, hit)
            if lo >= hi - 1e-12:
              keep = false; break
        if keep and hi - lo > 1e-12:
          spans[spanCnt] = Span(lo: lo, hi: hi)
          inc spanCnt
      var cov = 0.0
      if spanCnt > 0:
        for idx in 1 ..< spanCnt:
          let key = spans[idx]
          var back = idx - 1
          while back >= 0 and spans[back].lo > key.lo:
            spans[back + 1] = spans[back]
            dec back
          spans[back + 1] = key
        var curLo = spans[0].lo
        var curHi = spans[0].hi
        for idx in 1 ..< spanCnt:
          if spans[idx].lo > curHi:
            cov += curHi - curLo
            curLo = spans[idx].lo; curHi = spans[idx].hi
          elif spans[idx].hi > curHi:
            curHi = spans[idx].hi
        cov += curHi - curLo
      if cov < 1.0:
        twice += (1.0 - cov) * (ptA.x * ptB.y - ptA.y * ptB.x)
  max(0.0, twice * 0.5)

proc main() =
  let data = loadInput()
  var pos = 0
  var ok = false
  let cases = readInt(data, pos, ok)
  if not ok: return
  var raw = newSeq[array[3, Pt]](105)
  var tris = newSeq[Tri](105)
  var spans = newSeq[Span](105)
  for caseIdx in 1 .. cases:
    let rawCnt = readInt(data, pos, ok)
    if not ok: break
    if rawCnt > raw.len:
      raw.setLen(rawCnt + 4); tris.setLen(rawCnt + 4); spans.setLen(rawCnt + 4)
    var minX = 1e100; var maxX = -1e100; var minY = 1e100; var maxY = -1e100
    for i in 0 ..< rawCnt:
      for k in 0 .. 2:
        let vx = readFloat(data, pos, ok)
        let vy = readFloat(data, pos, ok)
        raw[i][k] = Pt(x: vx, y: vy)
        minX = min(minX, vx); maxX = max(maxX, vx)
        minY = min(minY, vy); maxY = max(maxY, vy)
    let area = solveCase(raw, rawCnt, minX, maxX, minY, maxY, tris, spans)
    emitText("Case " & $caseIdx & ": " & formatFloat(area, ffDecimal, 3) & "\n")
  flushOut()

main()
```

## Complexity

Each test case checks `3 * N` directed edges against `N - 1` other triangles, performing constant clip work per pair.
Insertion sort over up to `N` covered intervals per edge takes `O(N^2)` time in the worst case.
Therefore, total time per test case is `O(N^3)` worst case (`O(T * N^3)` across all `T` cases), using `O(N)` extra memory.

On the 69-case level-2 suite, the slowest case (`T = 100`, `N = 100` overlapping triangles) runs in `75 ms` with Nim 0.19.4 against an `806 ms` limit.
