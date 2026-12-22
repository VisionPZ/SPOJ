# EXCLSEC — Exclusive Security (SPOJ)

<https://www.spoj.com/problems/EXCLSEC/>

## Problem

XOR assigns each employee a distinct non-negative integer ID. Employees are grouped into `T` teams, where each team is an inclusive range `[A, B]` of the employee list.

A new employee ID `Y` is invalid if it matches an existing employee ID. It is also invalid if XORing `Y` with every ID in any team yields `0`.

Input contains multiple test cases ending with `0 0 0`. Each case gives `N T Q`, then `N` distinct employee IDs, `T` team pairs `A B`, and `Q` independent queries `Y`.

For each query, print `Y` if the ID is allowed or `N` if forbidden. End each test case with a single `-` line.

| Item | Bound |
|---|---|
| Employees `N`, teams `T`, queries `Q` | `1 <= N, T, Q <= 10^5` |
| Team range `A, B` | `1 <= A <= B <= N` |
| IDs `X_i`, queries `Y_j` | `0 <= X_i, Y_j <= 2^31 - 1` |
| Judge limit | 500 ms, 50000 B source, 1536 MB |

The sample case:

```
3 2 4
1 2 4
1 2
1 3
3
5
6
7
0 0 0
```

```
N
Y
Y
N
-
```

## Idea

XOR cancels any value paired with itself. So `Y xor X_A xor ... xor X_B = 0` holds only when `Y` equals the team XOR `X_A xor ... xor X_B`.

A prefix XOR array reduces each team XOR query from linear time to constant time. For team `[A, B]`, its XOR equals `prefixXor[B] xor prefixXor[A - 1]`.

Insert every existing employee ID and every team XOR into a single forbidden set. Because queries are independent, each query only checks membership in that set without inserting `Y`.

An open-addressing hash table stores packed 64-bit slots with a generation stamp in the upper 32 bits. Incrementing the stamp resets the table between test cases in constant time.

## Why It Works

Three properties make the lookup exact and fast.

1. **Prefix XOR cancellation.** Every element before `A` appears in both `prefixXor[B]` and `prefixXor[A - 1]`. XOR cancels those shared prefixes, leaving only `X_A xor ... xor X_B`.
2. **Exact forbidden set.** Two rules reject a query `Y`: matching any existing `X_i`, or matching any team XOR. Because `0` is a valid ID and team XOR, a stamp in the upper 32 bits marks empty slots instead of key `0`.
3. **Constant-time table reset.** Each test case increments `curStamp` and picks a power-of-two capacity at least `2 * (N + T) + 16`. Old slots carry older stamps, so lookups ignore stale entries without clearing memory.

A salted 32-bit mixing function spreads aligned or sequential keys across the table.

| Term | Meaning |
|---|---|
| `prefixXor[i]` | XOR of employee IDs `X_1` through `X_i` |
| `hashTable[idx]` | packed `(stamp shl 32) or key` slot |
| `curStampShift` | active generation stamp shifted to high 32 bits |
| `hashSalt` | per-case salt mixed into every key hash |

A script-traced worked example from `gen.py --trace`:

```
N=3 T=2 Q=4 ids=[1, 2, 4]
prefix=[0, 1, 3, 7]
team 1 [1, 2]: 3 ^ 0 = 3
team 2 [1, 3]: 7 ^ 0 = 7
query 3: forbidden=True -> N
query 5: forbidden=False -> Y
query 6: forbidden=False -> Y
query 7: forbidden=True -> N
-
```

## Code

**Salted key mixing.** Applies two avalanche multiply-xor rounds so structured keys spread across table slots.

```nim
proc mixKey(key, salt: uint32): uint32 {.inline.} =
  var h = key xor salt
  h = h xor (h shr 16)
  h = h * 0x7feb352d'u32
  h = h xor (h shr 15)
  h = h * 0x846ca68b'u32
  h = h xor (h shr 16)
  return h
```

**Stamped table setup.** Reuses one backing buffer and advances `curStamp` instead of zeroing the array each case.

```nim
proc prepareTable(itemCount: int) =
  var targetCap = 16
  let minCap = itemCount * 2 + 16
  while targetCap < minCap:
    targetCap = targetCap shl 1
  if hashTable.len < targetCap:
    hashTable.setLen(targetCap)
    curStamp = 1'u32
    for idx in 0 ..< targetCap:
      hashTable[idx] = 0'u64
  else:
    curStamp += 1'u32
    if curStamp == 0'u32:
      curStamp = 1'u32
      for idx in 0 ..< hashTable.len:
        hashTable[idx] = 0'u64
  tableMask = uint32(targetCap - 1)
  curStampShift = uint64(curStamp) shl 32
```

**Packed insert and lookup.** Compares the active stamp and 32-bit key in one 64-bit load.

```nim
proc insertKey(key: uint32) {.inline.} =
  let target = curStampShift or uint64(key)
  var idx = int(mixKey(key, hashSalt) and tableMask)
  let maskInt = int(tableMask)
  while true:
    let slot = hashTable[idx]
    if slot == target:
      return
    if (slot and stampMask) != curStampShift:
      hashTable[idx] = target
      return
    idx = (idx + 1) and maskInt

proc hasKey(key: uint32): bool {.inline.} =
  let target = curStampShift or uint64(key)
  var idx = int(mixKey(key, hashSalt) and tableMask)
  let maskInt = int(tableMask)
  while true:
    let slot = hashTable[idx]
    if slot == target:
      return true
    if (slot and stampMask) != curStampShift:
      return false
    idx = (idx + 1) and maskInt
```

**Main test-case loop.** Reads employees, computes prefix XORs, inserts forbidden keys, and answers each query independently.

```nim
    for idx in 1 .. employeeCount:
      insertKey(prefixXor[idx] xor prefixXor[idx - 1])
    var leftVal: uint32 = 0'u32
    var rightVal: uint32 = 0'u32
    for idx in 0 ..< teamCount:
      if not (readUint32(leftVal) and readUint32(rightVal)):
        break
      let teamXor = prefixXor[int(rightVal)] xor prefixXor[int(leftVal) - 1]
      insertKey(teamXor)
    var queryVal: uint32 = 0'u32
    for idx in 0 ..< queryCount:
      if not readUint32(queryVal):
        break
      appendAnswer(not hasKey(queryVal))
    appendSeparator()
```

Input uses a 256 KiB `stdin.readBuffer` loop and a hand-written unsigned integer scanner. Output buffers answers up to 256 KiB before writing, with a final flush on exit.

## Complexity

Let `S = N + T + Q` per test case.

- Time: `O(N + T + Q)` expected per test case.
- Space: `O(N + T)` across the prefix array and power-of-two table (load factor at most `0.5`).
- Input buffer: constant 256 KiB regardless of total file size.
- Measured on Nim 0.19.4: `17 ms` for two back-to-back max cases (`N = T = Q = 10^5`), under the 500 ms limit.
