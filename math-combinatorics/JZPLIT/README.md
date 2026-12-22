# JZPLIT — Turn on the lights (SPOJ)

https://www.spoj.com/problems/JZPLIT/

## Problem

An `n` by `m` grid holds one light and one switch in every cell. Flipping a switch toggles every light in its own row and its own column, counting the cell once. Given the starting grid where `0` means on and `1` means off, output a grid of switches to flip so every light turns on.

Input gives `n` and `m` on the first line. The next `n` lines hold `m` binary digits (`0` or `1`) for the starting grid.

Output prints `n` lines of `m` binary digits, where `1` flips that switch once and `0` leaves it alone. A valid answer always exists, and any valid answer is accepted.

This table lists the input bounds and judge limits.

| Item | Value |
| --- | --- |
| Grid rows `n` | `1 <= n <= 1000` |
| Grid columns `m` | `1 <= m <= 1000` |
| Time limit | `0.100s` |
| Source limit | `50000B` |

The full grid reaches one million cells and about one megabyte of output.

Sample input:

```text
2 3
010
010
```

Sample output:

```text
010
101
```

## Idea

Think of a toggle puzzle where flipping two switches cancels out like crossing the same item off a list twice. Only the odd-or-even count (parity) of flips in each row and column changes a light. You solve the grid in `O(nm)` time using one XOR formula from the row and column parities.

Each cell follows one equation modulo 2 (`XOR`). A naive Gaussian elimination treats all `n * m` cells as variables and needs `O((nm)^3)` work, which explodes at one million cells.

The parity formula computes each switch in constant time with zero matrix elimination.

## Why It Works

Let `A[r][c]` be the starting bit (`1` for off, `0` for on) and `X[r][c]` be the switch bit (`1` to flip). Let `R[r]` be the XOR of row `r` in `X`, and let `C[c]` be the XOR of column `c` in `X`.

1. Flipping switch `(r, c)` hits row `r` and column `c`, so light `(r, c)` toggles by `R[r] xor C[c] xor X[r][c]`.
2. Turning all lights on requires `R[r] xor C[c] xor X[r][c] = A[r][c]` for every cell.
3. Let `a_r[r]` be the XOR of row `r` in `A`, and let `a_c[c]` be the XOR of column `c` in `A`.
4. Trying `X[r][c] = A[r][c] xor a_r[r] xor a_c[c]` leaves a residual toggle of `(m and 1) * a_r[r] xor (n and 1) * a_c[c]`.
5. When both `n` and `m` are even, the residual is `0`, so the formula solves the grid directly.
6. When both `n` and `m` are odd, every solvable grid has all `a_r[r]` and `a_c[c]` equal, so they cancel to `0` and `X = A`.
7. When `n` is even and `m` is odd, every row shares the same parity `P`. Flipping all switches in row `0` toggles every light once if `P = 1`, which cancels the residual. Setting `rowParity[0] = 0` applies that extra row flip.
8. When `n` is odd and `m` is even, every column shares the same parity `P`. Setting `colParity[0] = 0` applies the matching extra column flip.

This table maps each grid parity case to the adjustment on the parity arrays.

| `n` parity | `m` parity | Adjustment | Result formula |
| --- | --- | --- | --- |
| even | even | none | `A[r][c] xor a_r[r] xor a_c[c]` |
| odd | odd | none | `A[r][c]` (since `a_r[r] = a_c[c]`) |
| even | odd | `rowParity[0] = 0` | row `0` drops `P` |
| odd | even | `colParity[0] = 0` | column `0` drops `P` |

Every case cancels the residual toggle in one branch and zero extra passes.

ASCII bytes `'0'` (`48`) and `'1'` (`49`) differ only in their lowest bit (`0` vs `1`). Reading `cellByte and 1` extracts the bit without subtraction. Writing `cellByte xor rowMask xor colParity[colIndex]` flips bit `0` in place and returns `'0'` or `'1'` directly.

Walk through the sample (`n = 2`, `m = 3`):

- Initial grid is `["010", "010"]`.
- `rowParity` is `[1, 1]` and `colParity` is `[0, 0, 0]`.
- Because `n` is even and `m` is odd, set `rowParity[0] = 0`, giving `[0, 1]`.
- Row `0` outputs `"010" xor 0 xor "000" = "010"`.
- Row `1` outputs `"010" xor 1 xor "000" = "101"`.
- Verifying flips gives row flip counts `[1, 0]` and column flip counts `[1, 1, 1]`.
- Every light ends at `0` (`["000", "000"]`).

## Code

Bulk input reader reads stdin into one growable string buffer in 256 KiB chunks.

```nim
proc readAllStdin(): string =
  var inputData = newString(initialInputBytes)
  var totalBytes = 0
  while true:
    if totalBytes + readChunkBytes > inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = readBuffer(stdin, addr inputData[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
  inputData.setLen(totalBytes)
  result = inputData
```

`readBuffer` avoids per-line overhead and keeps one flat byte buffer. Cost is `O(bytes)`.

Integer scanner skips whitespace and leading zeros before decoding `rowCount` and `colCount`.

```nim
proc nextInt(inputData: string, scanPos: var int, totalBytes: int): int =
  while scanPos < totalBytes and int(inputData[scanPos]) < digitZeroByte:
    inc scanPos
  var value = 0
  while scanPos < totalBytes:
    let byteValue = int(inputData[scanPos])
    if byteValue < digitZeroByte or byteValue > digitNineByte:
      break
    value = value * 10 + (byteValue - digitZeroByte)
    inc scanPos
  result = value
```

The byte range check avoids allocating token strings. Cost is `O(digits)`.

Grid loader stores raw `'0'`/`'1'` bytes and accumulates row and column parities in one pass.

```nim
  let totalCells = rowCount * colCount
  var grid = newSeq[uint8](totalCells)
  var rowParity = newSeq[uint8](rowCount)
  var colParity = newSeq[uint8](colCount)
  var cellIndex = 0
  for rowIndex in 0 ..< rowCount:
    var rowXor = 0'u8
    for colIndex in 0 ..< colCount:
      while scanPos < totalBytes and uint8(inputData[scanPos]) < uint8(digitZeroByte):
        inc scanPos
      let cellByte = uint8(inputData[scanPos])
      inc scanPos
      grid[cellIndex] = cellByte
      inc cellIndex
      let cellBit = cellByte and 1'u8
      rowXor = rowXor xor cellBit
      colParity[colIndex] = colParity[colIndex] xor cellBit
    rowParity[rowIndex] = rowXor
```

Skipping bytes below `digitZeroByte` (`48`) handles spaces, tabs, blank lines, and CRLF endings. Cost is `O(nm)`.

Parity adjustment cancels the residual toggle for mixed even/odd dimensions.

```nim
  let rowsEven = (rowCount and 1) == 0
  let colsEven = (colCount and 1) == 0
  if rowsEven and not colsEven:
    rowParity[0] = 0'u8
  elif not rowsEven and colsEven:
    colParity[0] = 0'u8
```

When both counts share the same parity, neither array changes. Cost is `O(1)`.

Buffered writer builds output rows in a 256 KiB buffer and flushes when the next row does not fit.

```nim
  var outputBuffer = newString(flushBlockBytes)
  var writePos = 0
  for rowIndex in 0 ..< rowCount:
    if writePos + colCount + 1 > flushBlockBytes:
      discard writeBuffer(stdout, addr outputBuffer[0], writePos)
      writePos = 0
    let rowOffset = rowIndex * colCount
    let rowMask = rowParity[rowIndex]
    for colIndex in 0 ..< colCount:
      outputBuffer[writePos] = char(grid[rowOffset + colIndex] xor rowMask xor colParity[colIndex])
      inc writePos
    outputBuffer[writePos] = '\n'
    inc writePos
  if writePos > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], writePos)
```

Flushing before overflow prevents out-of-bounds writes and caps output memory at 256 KiB. Cost is `O(nm)`.

## Complexity

Let `n` be the row count and `m` be the column count.

This table breaks down time and space across each phase of the program.

| Phase | Time | Space |
| --- | --- | --- |
| Read input buffer | `O(nm)` | `O(nm)` |
| Parse grid and parities | `O(nm)` | `O(nm)` |
| Adjust parities | `O(1)` | `O(1)` |
| Write output buffer | `O(nm)` | `O(1)` (fixed 256 KiB block) |
| Total | `O(nm)` | `O(nm)` |

The program stays linear in the grid size, while naive Gaussian elimination takes `O((nm)^3)` time.
