# HLPRSRCH — Help a researcher (SPOJ)

<https://www.spoj.com/problems/HLPRSRCH/>

## Problem

A colony starts with L bacteria, M of them mature. Every T units of time each mature bacterium produces N new bacteria, and each new bacterium matures after T units. Print the total population after Z units, where Z is a multiple of T.

Input is five integers, one per line: L, M, T, N and Z. Output is the single total count.

The bounds from the statement:

| Item | Bound |
|---|---|
| Initial bacteria L | 1 to 5 |
| Mature at the start M | 0 to L |
| Maturation and breeding period T | 1 to 5 |
| New bacteria per mature bacterium per T | 1 to 50 |
| Blocks Z/T | 1 to 4300 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

Every bound is tiny except the block count, which reaches 4300, so the answer grows far past 64 bits.

The first sample input:

```
3
2
3
1
3
```

The first sample output:

```
5
```

The second sample input:

```
2
0
1
1
100
```

The second sample output:

```
1146295688027634168202
```

## Idea

Think of a workshop where each mature machine builds N new machines every shift, and a new machine needs one shift before it can build. The state is the number of mature machines.

Group time into blocks of T units. Let `m_k` be the mature count at block k. The bacteria that breed during block k are the ones mature at block k-1, so the newborns are `N * m_{k-1}`. Those newborns mature one block later. So `m_k = m_{k-1} + N * m_{k-2}`, a Fibonacci-style recurrence with `m_0 = M` and `m_1 = L` (every initial bacterium is mature after the first block).

The answer is `m_q + N * m_{q-1}` with `q = Z / T`, because the newborns of the last block have not matured yet.

The program stores each count as a big integer in base 10^9 limbs and runs the recurrence once per block. One block costs one pass over the limbs. Simulating each bacterium one by one grows exponentially with q, which is hopeless at q = 4300.

Two stored terms and one big-integer pass per block turn an exponential story into a short loop.

## Why It Works

1. At time 0 there are M mature bacteria, and the L-M immature ones become mature after T units, so the mature count at block 1 is L.
2. During block k the breeders are exactly the bacteria mature at block k-1, so `N * m_{k-1}` newborns appear.
3. Those newborns mature during block k+1, which adds them to the mature count: `m_k = m_{k-1} + N * m_{k-2}`.
4. At block q the mature bacteria are `m_q` and the fresh newborns are `N * m_{q-1}`, so the total is their sum.
5. Every operation is exact integer arithmetic, so base 10^9 limbs give the exact decimal answer.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `m_k` | mature bacteria at block k |
| `q` | `Z / T`, the number of blocks |
| `N * m_{k-1}` | newborns produced during block k |
| `m_q + N * m_{q-1}` | total population at time Z |

The table names the quantities that the recurrence carries.

A script-traced worked example with L=2, M=1, T=2, N=3 and Z=8:

```
block  time  mature  newborns  total
    0     0       1         0      2
    1     2       2         3      5
    2     4       5         6     11
    3     6      11        15     26
    4     8      26        33     59
```

At block 4 the mature count is 26 and the fresh newborns are 33, so the answer is 59. For the first sample the same rule gives `m_1 + N * m_0 = 3 + 1 * 2 = 5`.

## Code

**Big-integer multiply and add.** One pass computes `factor * multiplier + addend` in base 10^9.

```nim
proc mulAdd(factor: BigNumber, multiplier: int64, addend: BigNumber): BigNumber =
  var length = factor.len
  if addend.len > length:
    length = addend.len
  result = newSeq[int64](length + 1)
  var carry = 0'i64
  for index in 0..<length:
    var value = carry
    if index < factor.len:
      value += factor[index] * multiplier
    if index < addend.len:
      value += addend[index]
    result[index] = value mod digitBase
    carry = value div digitBase
  result[length] = carry
  while result.len > 1 and result[result.len - 1] == 0:
    result.setLen(result.len - 1)
```

A limb holds below 10^9 and the multiplier is at most 50, so each product fits in a 64-bit integer. The trailing trim drops a zero top limb that the carry slot can leave behind.

**Decimal print.** The top limb prints plain and every lower limb prints padded to nine digits.

```nim
proc toDecimal(value: BigNumber): string =
  result = $value[value.len - 1]
  var index = value.len - 2
  while index >= 0:
    var limb = $value[index]
    var pad = 9 - limb.len
    while pad > 0:
      result.add '0'
      pad -= 1
    result.add limb
    index -= 1
```

The padding is the edge case: without it, limb 7 after limb 12 would print as 127 instead of 12000000007.

**Integer scan.** Whitespace, tabs, CRLF and leading zeros all collapse in one digit scanner.

```nim
proc nextInt(): int64 =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0'i64
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int64(inputData[scanPos]) - 48)
    inc scanPos
  value
```

The scanner skips any non-digit byte, so the parser never depends on the line layout. It reads the whole stream once and costs one pass over the input bytes.

**The recurrence.** Two terms carry the state, then one final step adds the last newborns.

```nim
let blockCount = elapsed div maturationTime
var previous = fromInt(initialMature)
var current = fromInt(initialCount)
var blockIndex = 2'i64
while blockIndex <= blockCount:
  let nextValue = mulAdd(previous, birthRate, current)
  previous = current
  current = nextValue
  inc blockIndex

let answer = mulAdd(previous, birthRate, current)
stdout.write(toDecimal(answer))
stdout.write('\n')
```

`previous` holds `m_{k-2}` and `current` holds `m_{k-1}`. The loop runs at most 4299 times, and the answer line adds `N * m_{q-1}` to `m_q`.

## Complexity

Every phase is cheap, and the limb count is the only growing cost.

| Phase | Time | Space |
|---|---|---|
| Read five integers | O(input bytes) | O(input bytes) |
| Recurrence | O(q * d) | O(d) |
| Decimal print | O(d) | O(d) |

Here q is the block count and d is the limb count of the final number. At the maximum q = 4300 the answer has 3787 digits, so d is at most 421.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O(q * d) |
| Space | O(d) |

The worst case does about 1.8 million limb operations, far inside one second. Simulating each bacterium individually is exponential in q, while this loop is quadratic in the block count at worst.
