# EIGHTS — Triple Fat Ladies (SPOJ)

<https://www.spoj.com/problems/EIGHTS/>

## Problem

Given a rank `k`, find the `k`-th positive integer whose cube ends with the digits `888`.

Input starts with test count `t`, followed by `t` lines each holding one positive integer `k`. Output prints the `k`-th matching integer on its own line.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| rank `k` | `1 <= k <= 2 * 10^12` |
| answer bound | `< 2^63` |
| judge limits | 1 s, 1536 MB |

Every fourth-root cycle repeats with exact spacing `250`.

Sample in, sample out:

```
1
1
```

```
192
```

## Idea

Step along a fixed arithmetic ladder starting at `192` with stride `250`, like reading mile markers placed every quarter kilometer.

The algorithm is constant-time 64-bit arithmetic per query. Each test case costs one subtraction, one multiplication, and one addition.

Testing consecutive integers or odd-ending cubes one by one visits up to `5 * 10^14` candidates instead of one formula.

## Why It Works

Two facts prove the arithmetic progression.

1. A cube modulo `1000` depends only on `x mod 1000`, and testing `0..999` yields four roots: `192`, `442`, `692`, and `942`.
2. Those four roots sit evenly spaced by `250` (`442 - 192 = 250`, `692 - 442 = 250`, `942 - 692 = 250`, `1192 - 942 = 250`), so the entire infinite sequence is `192 + 250 * (k - 1)`.

This table names each term in the formula.

| term | meaning |
|---|---|
| `firstMatch` | smallest positive root `192`, whose cube is `7077888` |
| `stepStride` | constant spacing `250` between consecutive roots |
| `rankIndex - 1` | zero-based step count from `192` |

Verify the first four cubes modulo `1000`:

```
k = 1 -> 192^3 =   7,077,888  (ends in 888)
k = 2 -> 442^3 =  86,350,888  (ends in 888)
k = 3 -> 692^3 = 331,373,888  (ends in 888)
k = 4 -> 942^3 = 835,896,888  (ends in 888)
```

For `k = 2 * 10^12`, the result reaches `5 * 10^14 - 58`, which overflows 32-bit integers and requires 64-bit `int64_t`.

## Code

**Constants.** Every named constant uses `int64_t` so the arithmetic stays in 64 bits.

```cpp
static const int64_t firstMatch = 192;
static const int64_t stepStride = 250;
static const int inputBufferSize = 1 << 20;
static const int outputBufferSize = 1 << 17;
```

**Scanner.** A hand-written scanner reads the whole input in one `fread` and walks digits without allocating tokens.

```cpp
struct Scanner {
  char *buf;
  int pos;
  int len;

  Scanner() {
    buf = new char[inputBufferSize];
    pos = 0;
    len = fread(buf, 1, inputBufferSize, stdin);
  }

  ~Scanner() { delete[] buf; }

  int64_t nextInt64() {
    while (pos < len && buf[pos] <= ' ') pos = pos + 1;
    int64_t value = 0;
    while (pos < len && buf[pos] >= '0' && buf[pos] <= '9') {
      value = value * 10 + (buf[pos] - '0');
      pos = pos + 1;
    }
    return value;
  }
};
```

**Writer.** A buffered writer formats an `int64_t` by hand into a temporary array and flushes in 128 KiB blocks.

```cpp
struct Writer {
  char *buf;
  int pos;

  Writer() {
    buf = new char[outputBufferSize];
    pos = 0;
  }

  ~Writer() {
    flush();
    delete[] buf;
  }

  void flush() {
    if (pos > 0) {
      fwrite(buf, 1, pos, stdout);
      pos = 0;
    }
  }

  void writeInt64(int64_t v) {
    if (v == 0) {
      buf[pos++] = '0';
      return;
    }
    char tmp[20];
    int tmpPos = 20;
    while (v > 0) {
      tmp[--tmpPos] = '0' + (v % 10);
      v = v / 10;
    }
    while (tmpPos < 20) {
      buf[pos++] = tmp[tmpPos++];
      if (pos >= outputBufferSize) flush();
    }
  }

  void writeChar(char c) {
    buf[pos++] = c;
    if (pos >= outputBufferSize) flush();
  }
};
```

**Main driver.** Every test case executes in constant time.

```cpp
int main() {
  Scanner sc;
  Writer wr;
  int caseCount = (int)sc.nextInt64();
  for (int i = 0; i < caseCount; i++) {
    int64_t rankIndex = sc.nextInt64();
    int64_t answer = firstMatch + (rankIndex - 1) * stepStride;
    wr.writeInt64(answer);
    wr.writeChar('\n');
  }
  return 0;
}
```

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| formula per case | constant 64-bit arithmetic | constant |
| output write | one write per 128 KiB block | 128 KiB |
| total, for `t` cases | `O(t)` plus IO | `O(input bytes)` |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(t)` for `t` test cases |
| space | `O(input bytes)` |

Checking candidate cubes one by one costs `O(250 * k)` steps per query and times out for large `k`.