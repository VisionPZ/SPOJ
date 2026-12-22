# TELECOM — Telecommunications (SPOJ)

<https://www.spoj.com/problems/TELECOM/>

## Problem

A sender encodes a 64-bit number with a Hamming single-error-correcting code and transmits it as one integer. The channel may flip one bit. For each received integer, recover the original 64-bit number.

Input has several lines, each a non-negative decimal integer. The line `-1` ends the input. Output one decoded integer per input line.

| Item | Bound |
|---|---|
| Message X | unsigned 64-bit, 0 to 2^64 - 1 |
| Received Y | up to 71 bits, at most one bit wrong |
| Input length | unbounded, terminated by -1 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
0
81
-1
```

The sample output:

```
0
11
```

## Idea

A Hamming code stores the address of a bad bit in the parity checks that fail. Each failing check is one binary digit, so the flipped position is the XOR of the 1-based positions of the set bits.

Think of the row and column labels on a chessboard square: the two failing labels name the bad cell.

The message has 64 data bits and needs 7 parity bits, because 128 >= 64 + 7 + 1. Parity bits sit at positions 1, 2, 4, 8, 16, 32 and 64. Data bits fill the other positions in order, least significant first. On input, the program computes the syndrome, flips that one bit, and reads the data slots back.

One number costs a single pass over at most 71 bits, so the time is O(71) and the space is O(1) per number. A naive decoder flips each of the 71 candidate bits and re-checks every parity equation, which is 71 times more work.

The takeaway: the syndrome is the error address, so decoding is one XOR pass.

## Why It Works

1. Parity bit at position 2^k covers every position whose binary address has bit k set.
2. Even parity means the XOR of a covered group is 0 in a clean codeword.
3. One flipped bit breaks exactly the groups that cover it, so the broken groups spell its address.
4. The XOR of the set positions equals that address, so the syndrome is the error position.
5. Zero errors give syndrome 0, and one error gives a position from 1 to 71.
6. After the flip the codeword is exact, so the data slots give X back.
7. Seven parity bits cover 64 data bits, since 2^7 = 128 >= 64 + 7 + 1.

| Term | Meaning |
|---|---|
| `codeLength` | 71, the codeword length |
| `received` | the input value, possibly with one bad bit |
| `syndrome` | XOR of the set positions, the error address |
| `message` | the recovered 64-bit value |
| `dataIndex` | which message bit the current slot holds |
| `isParityPosition` | true for 1, 2, 4, ... |

A script trace for the sample value 81:

```
X          = 11
X bits LSB = 1101
data slots = [3, 5, 6, 7]
codeword   = 1010101  (position 1..7, Y = 85)
error pos  = 3  -> received 1000101  (Y = 81)
syndrome   = 1 xor 5 xor 7 = 3
corrected  = 1010101  (Y = 85)
data bits  = [1, 1, 0, 1]
decoded X  = 11
```

The syndrome 3 names position 3, and flipping it restores the codeword.

## Code

**Parity test.** A position is a parity slot exactly when it is a power of two.

```cpp
static bool isParityPosition(int position) {
  return (position & (position - 1)) == 0;
}
```

The expression clears the lowest set bit, so it is 0 only for powers of two.

**Decimal parse.** Values reach 71 bits, past 64-bit range, so they load into `Wide`.

```cpp
    Wide received = 0;
    while (scanPos < inputLength && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
      received = received * 10 + (Wide)(inputData[scanPos] - '0');
      scanPos++;
    }
```

`Wide` is `unsigned __int128`, which holds all 71 bits with room to spare.

**Syndrome.** XOR the 1-based position of every set bit.

```cpp
    Wide syndrome = 0;
    int position = 1;
    Wide remaining = received;
    while (remaining) {
      if (remaining & 1) syndrome ^= (Wide)position;
      remaining >>= 1;
      position++;
    }
```

The loop visits only the bits present in the value, so a small value costs little.

**Correction.** Flip the bad bit, when there is one.

```cpp
    if (syndrome != 0 && syndrome <= (Wide)codeLength) {
      received ^= (Wide)1 << (syndrome - 1);
    }
```

The range check keeps a stray high bit from shifting past the codeword.

**Data extraction.** Skip parity slots and pack the rest into `message`.

```cpp
    Small message = 0;
    int dataIndex = 0;
    for (int codePosition = 1; codePosition <= codeLength; codePosition++) {
      if (!isParityPosition(codePosition)) {
        if ((received >> (codePosition - 1)) & 1) {
          message |= (Small)1 << dataIndex;
        }
        dataIndex++;
      }
    }
```

Slot order is least significant first, so `dataIndex` matches the bit index of X.

**Output.** Digits are produced in reverse and emitted in blocks.

```cpp
    char digits[24];
    int digitCount = 0;
    if (message == 0) {
      digits[digitCount++] = '0';
    } else {
      while (message) {
        digits[digitCount++] = (char)('0' + (int)(message % 10));
        message /= 10;
      }
    }
    while (digitCount > 0) {
      outputBuffer.push_back(digits[--digitCount]);
    }
    outputBuffer.push_back('\n');
```

A 64-bit value has at most 20 digits, so `digits` is large enough.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(input bytes) | O(input bytes) |
| Syndrome | O(71) per number | O(1) |
| Correct and extract | O(71) per number | O(1) |
| Print | O(digits) per number | O(block) |

| Measure | Big O |
|---|---|
| Time | O(total input bits) |
| Space | O(input bytes) for the read buffer |

A naive decoder tries every bit flip and re-checks every parity group, which is O(71^2) per number. The syndrome pass does the same job in one linear scan.
