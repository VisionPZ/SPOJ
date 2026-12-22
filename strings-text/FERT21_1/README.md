# FERT21_1 — I Hate Parenthesis (SPOJ)

<https://www.spoj.com/problems/FERT21_1/>

## Problem

Given arithmetic expressions made of distinct uppercase letters, `+`, `*`, and parentheses, remove every parenthesis by multiplying sums out. Sort the resulting addends by descending factor count, then alphabetically inside each count, and sort letters alphabetically inside each addend.

The first line holds `T`, the number of test cases. Each of the next `T` lines holds one expression without spaces and at most 80 characters. Print one expanded expression per line.

The bounds from the statement and judge metadata:

| Item | Bound |
|---|---|
| Test cases `T` | not bounded in statement |
| Line length | at most 80 characters |
| Symbols | uppercase `A` to `Z` (each at most once per line), `+`, `*`, `(`, `)` |
| Judge limits | 1 s to 2 s, 1536 MB, 50000 B source |

Because each letter appears at most once per line, an expression uses at most 26 letters and expands to at most 13122 distinct terms.

The sample input:

```text
2
C*(A+B)
(A+B+D*E)*C
```

The sample output:

```text
A*C+B*C
C*D*E+A*C+B*C
```

## Idea

Treat each product term as a fixed checklist of letters stamped onto one 32-bit number, like punch holes on a card. A recursive-descent parser expands the expression into packed `uint32` keys, sorts them descending with radix sort, and prints each term through lookup tables.

Adding two subexpressions concatenates their term slices, and multiplying disjoint terms reduces to integer addition of packed keys. Building and sorting string lists per node allocates millions of tiny objects, whereas packed keys run in `O(1)` per term pair with flat reused buffers.

Packing both factor count and reversed letter order into one key turns all sorting rules into a single descending integer order.

## Why It Works

1. Each letter appears at most once in an expression, so two branches of a `+` node hold disjoint letter sets.
2. No two expanded terms can share the same letter set, so every term has coefficient 1 and stays distinct.
3. Map letter `A` to bit 25, `B` to bit 24, down to `Z` at bit 0 inside a 26-bit mask.
4. For two terms with equal factor counts, the first differing letter is the highest differing bit in those reversed masks.
5. Storing `(factorCount shl 26) or mask` fits in 31 bits because `factorCount <= 26 < 32`.
6. Sorting those keys descending puts more factors first and breaks ties in exact alphabetical order.
7. Because multiplied subtrees have disjoint letter masks, `leftKey + rightKey` adds counts and merges bits without a carry across bit 26.
8. Splitting the 26-bit mask into 9, 9, and 8 bits lets three small tables format every term in at most three appends.
9. Maximizing `prod(k_i)` with `sum(k_i) <= 26` gives eight groups of 3 and one group of 2, so a single case has at most `3^8 * 2 = 13122` terms.

The main keys and constants:

| Term | Meaning |
|---|---|
| `popShift = 26` | bit shift storing the factor count above the 26-bit letter mask |
| `letterKey` | `(1 shl 26) or (1 shl (25 - letterIndex))` for one letter |
| `termPool` | flat reused array holding expanded term slices across recursive calls |
| `multiplyScratch` | flat reused buffer for products and radix-sort passes |
| `partGroupOne..Three` | prebuilt strings for letter slices `A..I`, `J..R`, and `S..Z` |

Every rule of the output format lives directly in the bit layout and lookup tables.

A script-traced worked example from `gen.py --trace`:

```text
C*(A+B) -> 2 terms: A*C+B*C
(A+B+D*E)*C -> 3 terms: C*D*E+A*C+B*C
```

In the second case, `C*D*E` has 3 factors so it precedes the 2-factor terms `A*C` and `B*C`, which sort alphabetically.

## Code

**Key creation.** Read one letter or parenthesized subexpression and push a single packed key for a leaf letter.

```nim
proc parseFactor(): TermSlice =
  if exprPos < exprLen and exprBuf[exprPos] == '(':
    exprPos += 1
    let inner = parseExpression()
    if exprPos < exprLen and exprBuf[exprPos] == ')':
      exprPos += 1
    return inner
  let ch = exprBuf[exprPos]
  exprPos += 1
  let letterIndex = ord(ch) - ord('A')
  let letterKey = (1'u32 shl popShift) or (1'u32 shl (letterCount - 1 - letterIndex))
  let writeOffset = poolTop
  ensurePoolCapacity(writeOffset + 1)
  termPool[writeOffset] = letterKey
  poolTop = writeOffset + 1
  return TermSlice(offset: writeOffset, length: 1)
```

Parentheses recurse directly into `parseExpression`, bounded by depth 39 on an 80-character line. Putting `A` at bit 25 avoids flipping bits during sorting. The call runs in `O(1)` outside recursion.

**Product expansion.** Multiply adjacent factors inside `parseProduct`, taking in-place shortcuts when either side holds one term.

```nim
    if currentLen == 1 and rightLen == 1:
      termPool[leftStart] = termPool[leftStart] + termPool[rightStart]
      poolTop = leftStart + 1
    elif rightLen == 1:
      let rightKey = termPool[rightStart]
      for idx in 0 ..< currentLen:
        termPool[leftStart + idx] = termPool[leftStart + idx] + rightKey
      poolTop = leftStart + currentLen
    elif currentLen == 1:
      let leftKey = termPool[leftStart]
      for idx in 0 ..< rightLen:
        termPool[leftStart + idx] = leftKey + termPool[rightStart + idx]
      currentLen = rightLen
      poolTop = leftStart + currentLen
    else:
      let productLen = currentLen * rightLen
      ensureScratchCapacity(productLen)
      var outIdx = 0
      for leftIdx in 0 ..< currentLen:
        let leftKey = termPool[leftStart + leftIdx]
        for rightIdx in 0 ..< rightLen:
          multiplyScratch[outIdx] = leftKey + termPool[rightStart + rightIdx]
          outIdx += 1
      ensurePoolCapacity(leftStart + productLen)
      copyMem(addr termPool[leftStart], addr multiplyScratch[0], productLen * sizeof(uint32))
      currentLen = productLen
      poolTop = leftStart + currentLen
```

Single-term shortcuts skip `multiplyScratch` completely and keep `poolTop` tight. Adding keys merges both letter masks and factor counts in one instruction because letters never repeat. Each pair is produced once, so the work equals the output term count.

**Radix sort.** Sort packed keys descending with insertion sort for small counts and byte-wise LSD radix sort for larger ones.

```nim
  var diffBits = 0'u32
  for idx in 1 ..< termCount:
    diffBits = diffBits or (termPool[idx] xor firstKey)
  var srcIsScratch = false
  var counts: array[radixBuckets, int]
  var offsets: array[radixBuckets, int]
  for shiftBits in [0, 8, 16, 24]:
    if ((diffBits shr shiftBits) and 0xFF'u32) == 0:
      continue
    for bucket in 0 ..< radixBuckets:
      counts[bucket] = 0
```

Checking `diffBits` skips any byte where every key agrees, saving full passes on uniform expressions. Reversing bucket offsets produces descending order directly. Total sort work stays linear in `termCount`.

**Table formatting.** Emit one expanded term by slicing its 26-bit mask into three prebuilt string tables.

```nim
proc appendTermMask(rawKey: uint32) =
  let mask = rawKey and letterMaskAll
  let partOne = int((mask shr groupOneShift) and nineBitMask)
  let partTwo = int((mask shr groupTwoShift) and nineBitMask)
  let partThree = int(mask and eightBitMask)
  var wrotePart = false
  if partOne != 0:
    outputBuffer.add partGroupOne[partOne]
    wrotePart = true
  if partTwo != 0:
    if wrotePart:
      outputBuffer.add '*'
    outputBuffer.add partGroupTwo[partTwo]
    wrotePart = true
  if partThree != 0:
    if wrotePart:
      outputBuffer.add '*'
    outputBuffer.add partGroupThree[partThree]
```

Stripping the top count bits keeps only the 26 letter bits. Checking `wrotePart` inserts `*` between non-empty groups and never leaves a stray star. Each term appends in constant time without scanning 26 letters.

## Complexity

Let `M` be the number of expanded terms in one case (`M <= 13122`), and `L <= 80` be the line length.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Table setup | `O(2^9 * 9)` | `O(1)` |
| Parse and expand | `O(L + M)` | `O(M)` |
| Sort terms | `O(M)` radix (`O(M^2)` when `M <= 32`) | `O(M)` |
| Format and write | `O(output bytes)` | `O(flushBlockBytes)` |

Every phase stays linear in the input or output size, with `M` capped at 13122 per line.

The overall asymptotic bounds per test case:

| Measure | Big O |
|---|---|
| Time | `O(L + M * K)` where `K <= 26` is max factors per term |
| Space | `O(M)` reused across cases (plus input buffer) |

A string-based implementation builds and compares `O(M log M)` heap strings of length `O(K)`, whereas packed keys eliminate comparisons and string allocations.
