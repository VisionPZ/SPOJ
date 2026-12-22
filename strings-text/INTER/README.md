# INTER — Intercept (SPOJ)

https://www.spoj.com/problems/INTER/

## Problem

The input is a stream of inverted binary records. Each `'0'` means bit `1`, and each `'1'` means bit `0`.

Each record holds three fields written most-significant bit first: a 32-bit divisor `n1`, a 16-bit length `n2`, and an `n2`-bit dividend `n3`. For each record, output the remainder `n3 mod n1` in the same inverted binary format without leading `'1'` characters (leading zeros in normal binary).

Input format:

- A continuous stream of `'0'` and `'1'` characters, possibly separated by whitespace.
- Roughly 200 records back to back until end of input.

Output format:

- One line per record containing the remainder in inverted binary.
- When the remainder is zero, print `1` (normal binary `0`).

The table below lists the problem constraints and judge limits.

| Field | Bound or limit |
|---|---|
| `n1` (divisor) | 32-bit unsigned integer (`1` to `2^32 - 1`) |
| `n2` (bit length of `n3`) | 16-bit unsigned integer (`0` to `65535`) |
| `n3` (dividend) | `n2`-bit non-negative integer |
| Records | About `200` |
| Time limit | `3.619 s` |
| Memory limit | `1536 MB` |
| Source limit | `500 B` |

The program stays inside the 500-byte source cap while handling full 13 MB streams.

Sample input:

```text
1111111111111111111111000100111011111111111011110011100111000100
1111111111111111111111000100101111111111111011000100100001000011111
```

Sample output:

```text
0101101001
0010001111
```

## Idea

Fold the remainder as you read digits left to right, like long division on paper. You never store the whole `65535`-bit number `n3`.

Each new bit doubles the running remainder, adds the bit, and takes the remainder modulo `n1` (Horner's rule modulo `n1`). A single bit takes constant time, and a 64-bit signed integer holds `2 * n1` without overflow.

A naive program builds a `65535`-bit integer for every record before dividing. Streaming modulo `n1` replaces big-integer memory and division with one small integer per record.

## Why It Works

1. Every inverted character `c` (`'0'` or `'1'`) maps to true bit `49 - ord(c)`.
2. A binary number updates by `value = 2 * value + bit` as each bit arrives from left to right.
3. Addition and multiplication commute with modulo `n1`, so taking `mod n1` after each bit produces the exact same final remainder.
4. Because `n1 <= 2^32 - 1` and `r < n1`, the intermediate value `2 * r + bit` is at most `2^33 - 3`. That fits inside a signed 64-bit integer (`int64`).
5. Building bits from right to left stops when `r` hits zero. This avoids leading `'1'`s and still prints `"1"` for zero.

The table below defines each variable in the algorithm.

| Term | Meaning |
|---|---|
| `s` | Entire raw input buffer |
| `p` | Current byte index inside `s` |
| `m` | Decoded 32-bit divisor `n1` stored in `int64` |
| `k` | Decoded 16-bit bit length `n2` of `n3` |
| `r` | Running remainder `n3 mod n1` |
| `t` | Inverted binary string for one output line |
| `o` | Combined output buffer written once at the end |

Using `int64` avoids signed 32-bit overflow when `n1` reaches `2^31` or higher.

Worked example for the first sample record (`m = 945`, `k = 16`, inverted `n3 = 0011100111000100`, true `n3 = 1100011000111011 = 50747`):

| Step | Bit | Previous `r` | Update | New `r` |
|---|---|---|---|---|
| 1 | `1` | `0` | `(0 + 1) mod 945` | `1` |
| 2 | `1` | `1` | `(2 + 1) mod 945` | `3` |
| 3 | `0` | `3` | `(6 + 0) mod 945` | `6` |
| 4 | `0` | `6` | `(12 + 0) mod 945` | `12` |
| 5 | `0` | `12` | `(24 + 0) mod 945` | `24` |
| 6 | `1` | `24` | `(48 + 1) mod 945` | `49` |
| 7 | `1` | `49` | `(98 + 1) mod 945` | `99` |
| 8 | `0` | `99` | `(198 + 0) mod 945` | `198` |
| 9 | `0` | `198` | `(396 + 0) mod 945` | `396` |
| 10 | `0` | `396` | `(792 + 0) mod 945` | `792` |
| 11 | `1` | `792` | `(1584 + 1) mod 945` | `640` |
| 12 | `1` | `640` | `(1280 + 1) mod 945` | `336` |
| 13 | `1` | `336` | `(672 + 1) mod 945` | `673` |
| 14 | `0` | `673` | `(1346 + 0) mod 945` | `401` |
| 15 | `1` | `401` | `(802 + 1) mod 945` | `803` |
| 16 | `1` | `803` | `(1606 + 1) mod 945` | `662` |

Converting `662` to binary gives `1010010110`, and flipping every bit gives `0101101001`.

## Code

Bulk input and state setup.

```nim
{.push checks:off.}
{.passC:"-O3".}
var
 s=stdin.readAll
 p=0
 o=""
```

`s` reads the whole input once, `p` tracks the scan offset, and `o` collects all output lines.

Bit reader that skips whitespace and flips `'0'` and `'1'`.

```nim
proc b:int64=
 while p<s.len and s[p]<'0':inc p
 if p<s.len:result=49-s[p].ord;inc p
 else:result=2
```

Every whitespace byte is below `'0'` (ASCII `48`). Returning `2` signals end of input without throwing an exception.

Record loop that decodes `m`, `k`, and folds `n3` modulo `m`.

```nim
while true:
 var m=b()
 if m>1:break
 for i in 1..31:m=m*2+b()
 var k,r=0'i64
 for i in 0..15:k=k*2+b()
 for i in 1..k:r=(r*2+b())mod m
```

The first bit checks for EOF before reading the remaining `31` bits of `m`. When `k` is zero, the last loop runs zero times and leaves `r` at zero.

Output formatter and single flush.

```nim
 var t=""
 while r>0 or t=="":t=char(49-(r and 1))&t;r=r shr 1
 o.add t&"\n"
stdout.write o
```

The `t==""` guard ensures remainder zero prints `"1"` instead of an empty line. One final write flushes all lines together.

## Complexity

Let `B` be the total number of bytes in the input stream, and `T` be the number of records. The table below breaks down time and space by phase.

| Phase | Time | Space |
|---|---|---|
| Bulk input read | `O(B)` | `O(B)` |
| Bit decoding and folding | `O(B)` | `O(1)` |
| Output formatting | `O(T log max n1)` | `O(T log max n1)` |
| Total | `O(B)` | `O(B)` |

With `T = 200` and `n2 <= 65535`, `B` is roughly `13.1 MB` and the output is at most `6600` bytes.

The naive method builds full `n2`-bit integers before dividing, using more memory and multi-word arithmetic. Streaming modulo `n1` runs in linear time over the input bytes with constant working state.
