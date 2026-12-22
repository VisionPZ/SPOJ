# NY10F — I2C (SPOJ)

https://www.spoj.com/problems/NY10F/

## Problem

You receive logic samples of two I2C bus lines: `SCL` (clock) and `SDA` (data).
Each data set holds one serial transaction with a start condition, a 7-bit slave address, a read/write bit, acknowledgments, data bytes, and a stop condition.
Print the transaction summary or the first detected error for each data set.

Input starts with `P`, the number of data sets.
Each data set starts with its number and `S`, the sample count, followed by `S` two-digit binary pairs wrapped at 40 samples per line.
Each pair gives `SCL` first and `SDA` second.

This table lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Data sets `P` | `1 <= P <= 1000` |
| Samples per set `S` | `1 <= S <= 1161` |
| Slave address `xx` | `00` to `7F` (7-bit hex) |
| Data byte count `n` | `1` to `128` |
| Time limit | `1000 ms` |
| Source limit | `50000 B` |
| Memory limit | `1536 MB` |

Print the data set number followed by one space and one of the six status strings.

Sample input:

```text
4
1 97
01111001110010001000100111011101110111001000100010011100100010001000100010001000
10001001110010001000100010011100100010001001110010001000100111001000100010001001
1100100010001001110111001000101111
2 169
01111000100010011100100010001001110010001000100010011100100010001000100010001000
10001001110010001000100010011100100010001001110010001000100111001000100010001001
11001000100010011101110010001000100111001000100111001000100010001000100111001000
10011100100111001000100010011100100010011101110010001000100010011100100010011101
110111001000101111
3 60
01111000100010001001110010011101110010001000100010011100100010001000100010001000
1000100111001000100010001001110010001111
4 40
01111000100010011101110010011100100111001111111111111111111111111111111111111111
```

Decoded output:

```text
1 READ OF 4 BYTES FROM SLAVE 47
2 WRITE OF 8 BYTES TO SLAVE 11
3 ERROR NO STOP BIT
4 ERROR NO ACK FROM SLAVE 1A
```

Sample 4 in the statement prints `0B`, while its binary address bits `0011010` decode directly to `1A`.

## Idea

Watch signal transitions pair by pair with a seven-state machine instead of buffering the whole waveform.
Wait for `SDA` to fall while `SCL` stays high to mark `START`.
Then sample one bit on every rising clock edge until `STOP` or the first missing acknowledgment.

The decoder consumes all `2 * S` binary digits for every data set even after an error.
That keeps the input cursor aligned with the next data set header.
At a byte boundary, a low clock run of two or more samples ending in `SDA = 0` and `SCL = 1` signals wait-mode release rather than a data bit.

## Why It Works

1. A `START` bit appears only on the transition `(1, 1) -> (1, 0)`.
2. A `STOP` bit appears only on the transition `(1, 0) -> (1, 1)`.
3. A simultaneous rise `(0, 0) -> (1, 1)` counts as a data bit of `1`, not a `STOP` bit.
4. Rising edges `(0, d) -> (1, d)` deliver seven address bits (MSB first), one read/write bit, and one address ACK bit.
5. An address ACK value of `1` triggers `ERROR NO ACK FROM SLAVE xx` before any later error check.
6. After address ACK `0`, every nine rising edges form eight data bits and one data ACK bit.
7. A data ACK value of `1` triggers `ERROR NO ACK FOR DATA` and stops further state changes.
8. At a byte boundary (`stReadDataBit`, `bitCount == 0`), holding `SCL = 0` for at least two samples before rising to `(1, 0)` marks a slave wait-mode ready handshake, so the decoder skips that edge before reading the next byte.
9. A normal frame ends with a `00 -> 10` setup edge before `10 -> 11` (`STOP`), so `STOP` accepts either `stReadDataBit` or `stReadDataAck`.

This table maps each state transition to the decoder action.

| State | Trigger | Next State or Result |
| :--- | :--- | :--- |
| `stWaitStart` | `(1, 1) -> (1, 0)` | `stReadAddr` |
| `stReadAddr` | rising edge, 7th bit | `stReadRw` |
| `stReadRw` | rising edge | `stReadAddrAck` |
| `stReadAddrAck` | rising edge, `SDA = 1` | `errNoAddrAck` |
| `stReadAddrAck` | rising edge, `SDA = 0` | `stReadDataBit` |
| `stReadDataBit` (`bitCount = 0`) | `sclLowRun >= 2`, rise to `(1, 0)` | wait-mode release, stay at `bitCount = 0` |
| `stReadDataBit` | rising edge, 8th bit | `stReadDataAck` |
| `stReadDataAck` | rising edge, `SDA = 1` | `errNoDataAck` |
| `stReadDataAck` | rising edge, `SDA = 0` | increment `byteCount`, `stReadDataBit` |
| data states | `(1, 0) -> (1, 1)` | `okRead` or `okWrite` |
| end of samples | `stWaitStart` | `errNoStart` |
| end of samples | any active state | `errNoStop` |

Each sample updates the machine in constant time and handles arbitrary stretch lengths.

Worked trace for sample 4 (`4 40`):

- Samples `0..2` give `01`, `11`, `10`, so `(1, 1) -> (1, 0)` starts decoding.
- The next seven rising edges read `0, 0, 1, 1, 0, 1, 0`, forming address `0x1A`.
- The eighth rising edge reads `1` (read mode), and the ninth rising edge `(0, 0) -> (1, 1)` reads `1` (no ACK).
- The machine records `errNoAddrAck` with `slaveAddr = 0x1A` and ignores the remaining `11` padding samples.

## Code

The transition loop scans each sample once and consumes every binary digit to keep later data sets aligned.

```nim
    for sampleIdx in 0..<sampleCount:
      let curScl = nextBit(rawInput, scanPos)
      let curSda = nextBit(rawInput, scanPos)

      if sampleIdx > 0 and busState != stDone:
        if busState == stWaitStart:
          if prevScl == 1 and curScl == 1 and prevSda == 1 and curSda == 0:
            busState = stReadAddr
            slaveAddr = 0
            bitCount = 0
            sclLowRun = 0
        else:
          if curScl == 0:
            inc(sclLowRun)
          else:
            if prevScl == 1 and prevSda == 0 and curSda == 1:
              if busState == stReadDataBit or busState == stReadDataAck:
                outcome = if readMode == 1: okRead else: okWrite
              else:
                outcome = errNoStop
              busState = stDone
            elif prevScl == 0:
              let isWaitReady = (
                busState == stReadDataBit and
                bitCount == 0 and
                curSda == 0 and
                sclLowRun >= 2
              )
              if not isWaitReady:
                case busState
                of stReadAddr:
                  slaveAddr = (slaveAddr shl 1) or curSda
                  inc(bitCount)
                  if bitCount == 7:
                    busState = stReadRw
                of stReadRw:
                  readMode = curSda
                  busState = stReadAddrAck
                of stReadAddrAck:
                  if curSda == 1:
                    outcome = errNoAddrAck
                    busState = stDone
                  else:
                    bitCount = 0
                    byteCount = 0
                    busState = stReadDataBit
                of stReadDataBit:
                  inc(bitCount)
                  if bitCount == 8:
                    busState = stReadDataAck
                of stReadDataAck:
                  if curSda == 1:
                    outcome = errNoDataAck
                    busState = stDone
                  else:
                    inc(byteCount)
                    bitCount = 0
                    busState = stReadDataBit
                else:
                  discard
            sclLowRun = 0

      prevScl = curScl
      prevSda = curSda
```

## Complexity

Let `P` be the number of data sets and `S` be the samples per data set.
Reading the input and stepping through every sample runs in `O(sum(S))` time.
With `P <= 1000` and `S <= 1161`, the solver scans at most `1,161,000` samples in one pass.

- Time: `O(sum(S))` across all data sets, with constant work per sample.
- Space: `O(input bytes)` for the bulk input buffer and `O(1)` working state per data set.
- Output buffer: `O(1)` capped at `256 KiB` before flushing to standard output.
