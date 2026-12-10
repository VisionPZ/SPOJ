# ROLLBALL — The Rolling Ball (SPOJ)

<https://www.spoj.com/problems/ROLLBALL/>

## Problem

A ball rolls without slipping inside a fixed cone and sweeps around it in a steady horizontal circle. For every input line, report the radius of the circle that the contact points trace on the ball in the limit of unbounded rolling speed.

Each line holds three integers `l`, `R`, and `u`. Here `l` is the radius of the circle traced by the ball's center, `R` is the ball radius, and `u` is the cone half-angle in degrees. Print one rounded integer per line until end of input.

The bounds fix the numeric range and the input size:

| Item | Bound |
|---|---|
| center radius `l` | R < l ≤ 1000000 |
| ball radius `R` | 0 < R ≤ 1000 |
| cone angle `u` | 0 < u < 90 degrees |
| judge limit | 200 ms, 1536 MB |
| source limit | 50000 B |

The line count is the only size that grows, so the design targets one constant-cost pass per line.

Sample input: `220000 100 29`

Sample output: `46`

## Idea

Think of a coin spinning inside a bowl: once it spins fast enough, its tilt stops changing and it traces a steady circle. The ball behaves the same way. In the fast limit gravity's pull fades next to the spin terms, so the ball's spin direction settles to a fixed vector, and the contact points on the ball form a circle around that axis. Every line therefore costs one closed-form evaluation: a few multiplications, one square root, and one rounding. Searching over speeds would step through many values per line and still only approach the limit.

| Item | Bound |
|---|---|
| work per line | constant |
| work per input | one pass over lines |

That cost shape makes the problem a pure formula evaluation.

## Why It Works

1. The contact point sits at distance `R` from the ball center along the cone normal, so it lies at radius `l + R cos u` from the cone axis.
2. In the frame that turns with the ball's center, rolling without slipping ties the spin components to the turn rate: `R(ω_r sin u + ω_z cos u) = -Ω(l + R cos u)`.
3. Steady precession balances the change of angular momentum against the torque of gravity. Gravity's term carries a factor `1/Ω`, so it vanishes as the speed grows without bound.
4. The surviving spin direction is `w = (2.5 l sin u cos u, -(l(1 + 2.5 sin²u) + cos u))`.
5. The contact points trace a circle on the ball around `w`. Its radius is `R sin θ`, where `θ` is the angle between `w` and the contact normal `(cos u, -sin u)`.
6. Therefore `sin²θ = 1 - cos²θ`, with `cos θ = (w_x cos u - w_z sin u) / |w|`.

The table names the values used in the code.

| Term | Meaning |
|---|---|
| `centerRadius` | radius of the circle traced by the ball center |
| `ballRadius` | radius of the ball |
| `coneDegrees` | cone half-angle in degrees |
| `sineValue` | sine of the cone angle |
| `cosineValue` | cosine of the cone angle |
| `radialComponent` | first component of the spin direction |
| `axialComponent` | second component of the spin direction |
| `vectorLength` | length of the spin direction |
| `cosineTheta` | cosine of the angle between spin axis and contact normal |
| `sineThetaSquared` | one minus that cosine squared |
| `contactRadius` | radius of the contact circle on the ball |

Each term maps directly to one line of the formula.

The worked example uses the sample line 220000 100 29. The script prints the intermediate values below.

| Term | Value |
|---|---|
| `sineValue` | 0.484810 |
| `cosineValue` | 0.874620 |
| `radialComponent` | 233213.226443 |
| `axialComponent` | -349273.076956 |
| `vectorLength` | 419976.298467 |
| `cosineTheta` | 0.888869 |
| `sineThetaSquared` | 0.209912 |
| `contactRadius` | 45.816181 |
| `answer` | 46.000000 |

The final step adds one half and truncates, which rounds 45.816181 to 46.

## Code

**Scanning.** `nextDouble` walks the input bytes through a `cursor` pointer and stops at `endPtr`, so it never reads past the buffer.

```cpp
static inline double nextDouble(const char *&cursor, const char *endPtr) {
  while (cursor < endPtr && *cursor <= ' ') {
    ++cursor;
  }
  bool negative = false;
  if (cursor < endPtr && (*cursor == '-' || *cursor == '+')) {
    negative = *cursor == '-';
    ++cursor;
  }
  double value = 0.0;
  while (cursor < endPtr && *cursor >= '0' && *cursor <= '9') {
    value = value * 10.0 + double(*cursor - '0');
    ++cursor;
  }
  if (cursor < endPtr && *cursor == '.') {
    ++cursor;
    double place = 0.1;
    while (cursor < endPtr && *cursor >= '0' && *cursor <= '9') {
      value += double(*cursor - '0') * place;
      place *= 0.1;
      ++cursor;
    }
  }
  return negative ? -value : value;
}
```

The end check is the trap it avoids: a missing byte at the end of the buffer never becomes a read.

**Input path.** A regular file is mapped read-only, so the bytes are scanned in place with no copy. A pipe falls back to a buffer that doubles through `readStreamBytes`.

```cpp
  struct stat status;
  const char *cursor = nullptr;
  const char *endPtr = nullptr;
  char *mappedRegion = nullptr;
  char *heapBuffer = nullptr;
  if (fstat(0, &status) == 0 && S_ISREG(status.st_mode) && status.st_size > 0) {
    const size_t fileSize = size_t(status.st_size);
    void *mapped = mmap(nullptr, fileSize, PROT_READ, MAP_PRIVATE, 0, 0);
    if (mapped != MAP_FAILED) {
      mappedRegion = static_cast<char *>(mapped);
      cursor = mappedRegion;
      endPtr = mappedRegion + fileSize;
    }
  }
  if (cursor == nullptr) {
    size_t collectedBytes = 0;
    heapBuffer = readStreamBytes(collectedBytes);
    cursor = heapBuffer;
    endPtr = heapBuffer + collectedBytes;
  }
```

The mapped path copies nothing; the fallback path copies each byte only when the buffer doubles.

**Precomputation.** The sine and cosine of every whole degree are built once before the loop.

```cpp
  for (int degree = 0; degree <= maximumDegree; ++degree) {
    const double angle = double(degree) * degreesToRadians;
    sineTable[degree] = std::sin(angle);
    cosineTable[degree] = std::cos(angle);
  }
```

A whole-degree angle costs two table lookups; any other angle falls back to the library call.

**Formula.** Each triple turns into the spin direction, its angle with the contact normal, and the contact radius.

```cpp
    const double radialComponent =
        spinCoefficient * centerRadius * sineValue * cosineValue;
    const double axialComponent =
        -centerRadius * (1.0 + spinCoefficient * sineValue * sineValue) -
        cosineValue;
    const double vectorLength = std::sqrt(radialComponent * radialComponent +
                                          axialComponent * axialComponent);
    const double cosineTheta =
        (radialComponent * cosineValue - axialComponent * sineValue) /
        vectorLength;
    double sineThetaSquared = 1.0 - cosineTheta * cosineTheta;
    if (sineThetaSquared < 0.0) {
      sineThetaSquared = 0.0;
    }
    const int answer = int(ballRadius * std::sqrt(sineThetaSquared) + 0.5);
```

The clamp keeps a rounded cosine from turning into a square root of a negative number.

**Answer text.** Each answer is written as digits followed by a newline, directly into the block.

```cpp
    char reversedDigits[12];
    int digitCount = 0;
    int remaining = answer;
    if (remaining == 0) {
      reversedDigits[digitCount] = '0';
      digitCount = 1;
    } else {
      while (remaining > 0) {
        reversedDigits[digitCount] = char('0' + remaining % 10);
        remaining /= 10;
        ++digitCount;
      }
    }
    while (digitCount > 0) {
      --digitCount;
      outputBuffer[outputPos] = reversedDigits[digitCount];
      ++outputPos;
    }
    outputBuffer[outputPos] = '\n';
    ++outputPos;
```

Digits come out reversed from the modulo loop, so the copy runs backwards.

The scan stops when `cursor` reaches `endPtr`. The writer flushes only when the block fills, so the hot loop performs no heap allocation.

## Complexity

The work is one formula evaluation per input line.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over all bytes | mapped file or one growable buffer |
| Formula | constant work per triple | two tables of 91 doubles |
| Output | one copy per answer | one 128 KiB block |

The input buffer dominates memory use.

| Measure | Big O |
|---|---|
| Time | O(I + L) for I input bytes and L lines |
| Space | O(I) |

A spin simulation needs many steps per speed and still only approximates the limit; this code needs one arithmetic expression per line.
