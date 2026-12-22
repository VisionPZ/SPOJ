# POCALC2 — Modern Pocket Calculator (SPOJ)

Source: https://www.spoj.com/problems/POCALC2/

## Problem

Each test case gives one expression on either one line or three lines.
Numbers are non-negative decimals, fractions, or mixed numbers, separated from operators (`+`, `-`, `x`, `:`) by spaces.
The expression contains between 1 and 9 numbers with standard operator precedence.

Print the reduced fraction or mixed number, then ` [S-D] `, then the exact decimal expansion.
Repeating decimals mark the repeating cycle with underscores on the line above.
Integers use one line, fractions use three lines, and blank lines separate consecutive test cases.

## Idea

The solution stores every value as an exact signed rational backed by base-$10^9$ big integers.
Big integers prevent intermediate overflow when large denominators cancel only in later terms.

Token parity separates fraction bars from minus signs during parsing.
Odd-indexed tokens are always operators, and even-indexed tokens are always numbers.
A fraction token reads numerator and denominator digits from the exact column span of its dash bar.

Evaluation accumulates completed additive terms in `total` and folds multiplicative chains into `term`.
This computes `x` and `:` before `+` and `-` in a single left-to-right pass.

For decimal output, the code strips all factors of 2 and 5 from the reduced denominator.
The larger count gives the exact non-repeating prefix length.
Long division then emits the repeating cycle until the starting remainder reappears.

The table below maps each formatting rule to the formula in `formatResult`.

| Output element | Rule |
| :--- | :--- |
| Sign prefix | `"-"` when negative and nonzero, placed directly before the integer or bar |
| Bar length | `max(len(num), len(den))` |
| Shorter part padding | `(barLen - partLen + 1) div 2` spaces from the left edge of the bar |
| Vinculum start column | `prefix.len + barLen + 7 + decPrefix.len` |

Every row shifts odd-width mismatches one column to the right and avoids trailing spaces.

## Why It Works

Write a reduced denominator as $q = 2^a 5^b m$ with $\gcd(m, 10) = 1$.
Multiplying the fraction by $10^{\max(a, b)}$ cancels every factor of 2 and 5.
After $\max(a, b)$ steps, the remainder $r$ is zero or divisible by $2^a 5^b$.

When $r$ is nonzero, multiplication by 10 permutes the residues modulo $m$.
Therefore the first repeat of $r$ occurs exactly at the minimal cycle length.

Cross-canceling with `gcdB` inside `ratMul` and `ratAdd` keeps intermediate integers small.
A `uint64` fast path inside `gcdB` handles operands under $10^{18}$ without big-integer division.
Because `evalGroup` checks `term.num.len > 0` before negating, zero never prints as `-0`.

## Code

The complete Nim implementation in `solution.nim` handles parsing, exact rational arithmetic, and formatted output.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  Base = 1000000000'u32
  Base64 = 1000000000'u64
  Chunk = 1 shl 18

type
  Big = seq[uint32]
  Rat = object
    neg: bool
    num, den: Big

var
  obuf = newStringOfCap(Chunk + 4096)
  inp: string
  nLo, nHi, eLo, eHi, dLo, dHi: int

proc flushOut() =
  if obuf.len > 0:
    discard stdout.writeBuffer(addr obuf[0], obuf.len)
    obuf.setLen(0)

proc put(s: string) =
  obuf.add(s)
  if obuf.len >= Chunk: flushOut()

proc putRep(c: char, n: int) =
  for i in 0 ..< n: obuf.add(c)
  if obuf.len >= Chunk: flushOut()

proc trim(a: var Big) =
  while a.len > 0 and a[a.len - 1] == 0'u32: a.setLen(a.len - 1)

proc cmpB(a, b: Big): int =
  if a.len != b.len: return (if a.len < b.len: -1 else: 1)
  for i in countdown(a.len - 1, 0):
    if a[i] != b[i]: return (if a[i] < b[i]: -1 else: 1)
  0

proc addB(a, b: Big): Big =
  let n = max(a.len, b.len); result.setLen(n + 1); var c = 0'u64
  for i in 0 ..< n:
    let s = c + (if i < a.len: uint64(a[i]) else: 0'u64) + (if i < b.len: uint64(b[i]) else: 0'u64)
    if s >= Base64: result[i] = uint32(s - Base64); c = 1'u64
    else: result[i] = uint32(s); c = 0'u64
  if c > 0'u64: result[n] = 1'u32
  trim(result)

proc subB(a, b: Big): Big =
  result.setLen(a.len); var bor = 0'i64
  for i in 0 ..< a.len:
    var d = int64(a[i]) - bor - (if i < b.len: int64(b[i]) else: 0'i64)
    if d < 0: d += int64(Base); bor = 1
    else: bor = 0
    result[i] = uint32(d)
  trim(result)

proc mulB(a, b: Big): Big =
  if a.len == 0 or b.len == 0: return @[]
  result.setLen(a.len + b.len)
  for i in 0 ..< a.len:
    if a[i] == 0'u32: continue
    var c = 0'u64; var j = 0
    while j < b.len or c > 0'u64:
      let cur = uint64(result[i + j]) + uint64(a[i]) * (if j < b.len: uint64(b[j]) else: 0'u64) + c
      result[i + j] = uint32(cur mod Base64); c = cur div Base64; inc j
  trim(result)

proc divModSmall(a: Big, dv: uint32): (Big, uint32) =
  var q = newSeq[uint32](a.len); var rem = 0'u64
  for i in countdown(a.len - 1, 0):
    let cur = rem * Base64 + uint64(a[i])
    q[i] = uint32(cur div uint64(dv)); rem = cur mod uint64(dv)
  trim(q); (q, uint32(rem))

proc divModB(a, b: Big): (Big, Big) =
  if cmpB(a, b) < 0: return (@[], a)
  if b.len == 1:
    let (q, r) = divModSmall(a, b[0])
    return (q, (if r == 0'u32: @[] else: @[r]))
  var rem: Big
  var q = newSeq[uint32](a.len)
  for i in countdown(a.len - 1, 0):
    rem.setLen(rem.len + 1)
    for j in countdown(rem.len - 1, 1): rem[j] = rem[j - 1]
    rem[0] = a[i]; trim(rem)
    if cmpB(rem, b) >= 0:
      var lo = 1'u32; var hi = Base - 1'u32; var best = 1'u32
      while lo <= hi:
        let mid = lo + ((hi - lo) shr 1)
        if cmpB(mulB(b, @[mid]), rem) <= 0: best = mid; lo = mid + 1'u32
        else: hi = mid - 1'u32
      q[i] = best; rem = subB(rem, mulB(b, @[best]))
  trim(q); (q, rem)

proc divB(a, b: Big): Big = divModB(a, b)[0]

proc gcdB(x, y: Big): Big =
  var a = x; var b = y
  while b.len > 0:
    if a.len <= 2 and b.len <= 2:
      var ua = (if a.len == 2: uint64(a[1]) * Base64 + uint64(a[0]) elif a.len == 1: uint64(a[0]) else: 0'u64)
      var ub = (if b.len == 2: uint64(b[1]) * Base64 + uint64(b[0]) else: uint64(b[0]))
      while ub != 0'u64:
        let t = ua mod ub; ua = ub; ub = t
      while ua > 0'u64:
        result.add(uint32(ua mod Base64)); ua = ua div Base64
      return
    let r = divModB(a, b)[1]
    a = b; b = r
  a

proc fromDigits(s: string): Big =
  var st = 0; while st < s.len and s[st] == '0': inc st
  var pos = s.len
  while pos > st:
    let lo = max(pos - 9, st); var v = 0'u32
    for i in lo ..< pos: v = v * 10'u32 + uint32(ord(s[i]) - ord('0'))
    result.add(v); pos = lo
  trim(result)

proc toStr(a: Big): string =
  if a.len == 0: return "0"
  result = $a[a.len - 1]
  for i in countdown(a.len - 2, 0):
    let s = $a[i]
    for j in 0 ..< 9 - s.len: result.add('0')
    result.add(s)

proc ratZ(): Rat = Rat(neg: false, num: @[], den: @[1'u32])

proc ratNorm(neg: bool, n, d: Big): Rat =
  if n.len == 0: return ratZ()
  let g = gcdB(n, d)
  Rat(neg: neg, num: divB(n, g), den: divB(d, g))

proc ratAdd(a, b: Rat): Rat =
  if a.num.len == 0: return b
  if b.num.len == 0: return a
  let g = gcdB(a.den, b.den)
  let da = divB(a.den, g); let db = divB(b.den, g)
  let ta = mulB(a.num, db); let tb = mulB(b.num, da)
  let cd = mulB(da, b.den)
  if a.neg == b.neg: return ratNorm(a.neg, addB(ta, tb), cd)
  let c = cmpB(ta, tb)
  if c == 0: ratZ()
  elif c > 0: ratNorm(a.neg, subB(ta, tb), cd)
  else: ratNorm(b.neg, subB(tb, ta), cd)

proc ratMul(a, b: Rat): Rat =
  if a.num.len == 0 or b.num.len == 0: return ratZ()
  let g1 = gcdB(a.num, b.den); let g2 = gcdB(b.num, a.den)
  Rat(neg: a.neg != b.neg, num: mulB(divB(a.num, g1), divB(b.num, g2)), den: mulB(divB(a.den, g2), divB(b.den, g1)))

proc nextDigit(rem: var Big, den: Big): char =
  rem = mulB(rem, @[10'u32])
  var d = 0'u32
  while d < 9'u32:
    if cmpB(mulB(den, @[d + 1'u32]), rem) > 0: break
    inc d
  if d > 0'u32: rem = subB(rem, mulB(den, @[d]))
  char(ord('0') + int(d))

proc isSp(c: char): bool = c == ' ' or c == '\t' or c == '\r'

proc digitsIn(lo, hi: int): string =
  for i in lo ..< hi:
    if inp[i] >= '0' and inp[i] <= '9': result.add(inp[i])

proc parseNum(lo, hi: int): Rat =
  var dash, dot = -1
  for i in lo ..< hi:
    if inp[eLo + i] == '-' and dash < 0: dash = i
    elif inp[eLo + i] == '.' and dot < 0: dot = i
  if dash < 0:
    if dot < 0: return Rat(neg: false, num: fromDigits(digitsIn(eLo + lo, eLo + hi)), den: @[1'u32])
    var fEnd = hi
    while fEnd > dot + 1 and inp[eLo + fEnd - 1] == '0': dec fEnd
    let nv = fromDigits(digitsIn(eLo + lo, eLo + dot) & digitsIn(eLo + dot + 1, eLo + fEnd))
    if fEnd == dot + 1: return Rat(neg: false, num: nv, den: @[1'u32])
    var p = "1"
    for k in dot + 1 ..< fEnd: p.add('0')
    return ratNorm(false, nv, fromDigits(p))
  let w = if dash > lo: fromDigits(digitsIn(eLo + lo, eLo + dash)) else: @[]
  let nv = fromDigits(digitsIn(nLo + dash, min(nLo + hi, nHi)))
  let dv = fromDigits(digitsIn(dLo + dash, min(dLo + hi, dHi)))
  ratNorm(false, (if w.len == 0: nv else: addB(mulB(w, dv), nv)), dv)

proc evalGroup(loA, hiA: array[3, int], cnt: int): Rat =
  let hf = cnt == 3
  nLo = if hf: loA[0] else: 0
  nHi = if hf: hiA[0] else: 0
  eLo = if hf: loA[1] else: loA[0]
  eHi = if hf: hiA[1] else: hiA[0]
  dLo = if hf: loA[2] else: 0
  dHi = if hf: hiA[2] else: 0
  var i, tok = 0; var total, term = ratZ(); var termNeg = false; var op = '+'
  let eLen = eHi - eLo
  while i < eLen:
    while i < eLen and isSp(inp[eLo + i]): inc i
    if i >= eLen: break
    let s0 = i
    while i < eLen and not isSp(inp[eLo + i]): inc i
    if (tok and 1) == 1: op = inp[eLo + s0]
    else:
      let val = parseNum(s0, i)
      if tok == 0: term = val
      elif op == 'x': term = ratMul(term, val)
      elif op == ':': term = ratMul(term, Rat(neg: val.neg, num: val.den, den: val.num))
      else:
        if termNeg and term.num.len > 0: term.neg = not term.neg
        total = ratAdd(total, term); term = val; termNeg = (op == '-')
    inc tok
  if termNeg and term.num.len > 0: term.neg = not term.neg
  ratAdd(total, term)

proc countFac(a: var Big, p: uint32): int =
  while true:
    let (q, r) = divModSmall(a, p)
    if r != 0'u32: break
    a = q; inc result

proc formatResult(res: Rat) =
  let (whole, frac) = divModB(res.num, res.den)
  let wStr = toStr(whole); let sign = if res.neg: "-" else: ""
  if frac.len == 0:
    put(sign & wStr & " [S-D] " & sign & wStr & "\n"); return
  var dr = res.den
  let pre = max(countFac(dr, 2'u32), countFac(dr, 5'u32))
  var rem = frac; var nonRep, rep = ""
  for k in 0 ..< pre: nonRep.add(nextDigit(rem, res.den))
  if rem.len > 0:
    let sRem = rem
    while true:
      rep.add(nextDigit(rem, res.den))
      if cmpB(rem, sRem) == 0: break
  let pfx = sign & (if whole.len == 0: "" else: wStr)
  let nStr = toStr(frac); let dStr = toStr(res.den)
  let barLen = max(nStr.len, dStr.len)
  let nPad = (barLen - nStr.len + 1) div 2
  let dPad = (barLen - dStr.len + 1) div 2
  let dPfx = sign & wStr & "." & nonRep
  putRep(' ', pfx.len + nPad); put(nStr)
  if rep.len > 0:
    putRep(' ', barLen + 7 + dPfx.len - nPad - nStr.len); putRep('_', rep.len)
  put("\n" & pfx); putRep('-', barLen); put(" [S-D] " & dPfx & rep & "\n")
  putRep(' ', pfx.len + dPad); put(dStr & "\n")

proc nextLine(pos, lo, hi: var int): bool =
  if pos >= inp.len: return false
  lo = pos; hi = pos
  while hi < inp.len and inp[hi] != '\n': inc hi
  pos = (if hi < inp.len: hi + 1 else: hi)
  while hi > lo and inp[hi - 1] == '\r': dec hi
  true

proc isBlank(lo, hi: int): bool =
  for i in lo ..< hi:
    if not isSp(inp[i]): return false
  true

proc main() =
  var buf = newString(Chunk)
  while true:
    let got = stdin.readBuffer(addr buf[0], Chunk)
    if got <= 0: break
    let prev = inp.len; inp.setLen(prev + got)
    for i in 0 ..< got: inp[prev + i] = buf[i]
  var pos, lo, hi, tc = 0
  while nextLine(pos, lo, hi):
    if not isBlank(lo, hi): break
  if lo >= hi: flushOut(); return
  var i = lo
  while i < hi and isSp(inp[i]): inc i
  while i < hi and inp[i] in '0'..'9':
    tc = tc * 10 + (ord(inp[i]) - ord('0')); inc i
  for k in 0 ..< tc:
    var loA, hiA: array[3, int]; var cnt = 0
    while nextLine(pos, lo, hi):
      if not isBlank(lo, hi): loA[0] = lo; hiA[0] = hi; cnt = 1; break
    if cnt == 0: break
    while nextLine(pos, lo, hi):
      if isBlank(lo, hi): break
      if cnt < 3: loA[cnt] = lo; hiA[cnt] = hi; inc cnt
    formatResult(evalGroup(loA, hiA, cnt))
    if k + 1 < tc: put("\n")
  flushOut()

main()
{.pop.}
```

## Complexity

Let $t < 1000$ be the test count, $n < 10$ the numbers per expression, and $d \le 100$ the decimal output length.
Let $L$ be the maximum limb count of intermediate big integers, which stays small under cancellation.

- Time: $O(t \cdot (n \cdot L^2 + d \cdot L))$ for parsing, exact rational evaluation, and long division.
- Space: $O(S + L + d)$, where $S$ is the input size buffered in memory.
