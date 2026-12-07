# ROLLBALL — The Rolling Ball (SPOJ)

<https://www.spoj.com/problems/ROLLBALL/>

## Problem

A ball rolls without slipping inside a cone and settles into a steady horizontal circle. For each input line, report the radius of the circle traced by the contact points on the ball once the rolling speed grows without bound.

Each line holds three integers `l`, `R`, and `u`. Here `l` is the radius of the circle traced by the ball's center, `R` is the ball radius, and `u` is the cone half-angle in degrees. Print one rounded integer per line until end of input.

The bounds fix the numeric range and the input size:

| Item | Bound |
|---|---|
| center radius `l` | R < l ≤ 1000000 |
| ball radius `R` | 0 < R ≤ 1000 |
| cone angle `u` | 0 < u < 90 degrees |
| input lines | at most 200000 |
| judge limit | 200 ms, 1536 MB |

The line count is the only size that grows, so the design targets one constant-cost pass per line.

Sample input: `220000 100 29`

Sample output: `46`

## Idea

Think of a coin spinning inside a bowl: once it spins fast enough, the circle it traces stops changing. That steady tilt fixes the contact circle, so one closed-form evaluation replaces any search over speeds. The code precomputes a cosine and two constants per degree, then each line costs a few multiplications, one square root, and one rounding. A speed simulation would step through many speeds per line and still only approach the limit.

The cost is one fixed-size formula per line.

| Item | Bound |
|---|---|
| work per line | constant |
| work per input | one pass over lines |

That cost shape makes the problem a pure formula evaluation.

## Why It Works

1. The contact point sits at distance `R` from the ball center along the cone normal.
2. The cone normal makes angle 90 - u with the downward vertical.
3. Gravity drops out of the angular equation as the orbital speed grows without bound.
4. The rolling constraint fixes the spin components around the center and vertical axes.
5. The contact circle radius equals `R` times the sine of the angle between the contact normal and the spin axis.
6. Algebra cancels the spin factor and leaves a ratio that depends on `l / R` and `u`.

The table names the values used in the code.

| Term | Meaning |
|---|---|
| `radiusRatio` | center radius divided by ball radius |
| `cosineValue` | cosine of the cone angle |
| `linearTermTable[coneDegrees]` | fixed mixed term for that angle |
| `quadraticTermTable[coneDegrees]` | fixed square term for that angle |
| `denominatorSquared` | sum under the square root |
| `contactRadius` | radius of the contact circle |

Each term maps directly to one line of the formula.

The worked example uses the sample line 220000 100 29. The script prints the intermediate values below.

| Term | Value |
|---|---|
| `sineValue` | 0.484810 |
| `cosineValue` | 0.874620 |
| `radiusRatio` | 2200.000000 |
| `linearTermTable` | 2.777094 |
| `quadraticTermTable` | 3.644204 |
| `denominatorSquared` | 17644058.403237 |
| `denominator` | 4200.483115 |
| `contactRadius` | 45.826355 |
| `answer` | 46.000000 |

The final step adds one half and truncates, which rounds 45.826355 to 46.

## Code

**Scanning.** `nextInt` walks the input bytes through a `cursor` pointer and stops at `endPtr`, so it never reads past the buffer.

```cpp
static inline int nextInt(const char *&cursor, const char *endPtr) {
  while (cursor < endPtr && *cursor <= ' ') {
    ++cursor;
  }
  int value = 0;
  while (cursor < endPtr && *cursor >= '0' && *cursor <= '9') {
    value = value * 10 + (*cursor - '0');
    ++cursor;
  }
  return value;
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

```cpp
static char *readStreamBytes(size_t &collectedBytes) {
  size_t capacity = initialCapacityBytes;
  char *buffer = static_cast<char *>(std::malloc(capacity));
  collectedBytes = 0;
  for (;;) {
    if (collectedBytes == capacity) {
      capacity *= 2;
      buffer = static_cast<char *>(std::realloc(buffer, capacity));
    }
    const size_t gotBytes =
        std::fread(buffer + collectedBytes, 1, capacity - collectedBytes, stdin);
    if (gotBytes == 0) {
      break;
    }
    collectedBytes += gotBytes;
  }
  return buffer;
}
```

**Precomputation.** The trigonometric values and inverse ball radii are built once before the loop.

```cpp
  for (int degree = 0; degree <= maximumDegree; ++degree) {
    const double angle = double(degree) * degreesToRadians;
    const double sineValue = std::sin(angle);
    const double cosineValue = std::cos(angle);
    const double sineSquared = sineValue * sineValue;
    cosineTable[degree] = cosineValue;
    linearTermTable[degree] = 2.0 * cosineValue * (1.0 + spinFactor * sineSquared);
    quadraticTermTable[degree] = 1.0 + largeSpinFactor * sineSquared;
  }

  for (int ballRadius = 1; ballRadius <= maximumBallRadius; ++ballRadius) {
    inverseBallRadius[ballRadius] = 1.0 / double(ballRadius);
  }
```

The tables reduce each line to one cosine lookup and two constant lookups per degree. The inverse table replaces a division.

**Answer text.** Every answer string is written once into `answerText`, with its byte count in `answerLength`.

```cpp
  for (int answer = 0; answer <= maximumAnswer; ++answer) {
    char reversedDigits[5];
    int digitCount = 0;
    int remaining = answer;
    if (remaining == 0) {
      reversedDigits[0] = '0';
      digitCount = 1;
    } else {
      while (remaining > 0) {
        reversedDigits[digitCount] = char('0' + remaining % 10);
        remaining /= 10;
        ++digitCount;
      }
    }
    int writePos = 0;
    while (digitCount > 0) {
      --digitCount;
      answerText[answer][writePos] = reversedDigits[digitCount];
      ++writePos;
    }
    answerText[answer][writePos] = '\n';
    answerLength[answer] = writePos + 1;
  }
```

Each entry already ends in a newline, so the hot loop formats nothing.

**Main loop.** Each triple reads three integers, evaluates the formula, and copies the answer text into a 128 KiB block.

```cpp
  for (;;) {
    while (cursor < endPtr && *cursor <= ' ') {
      ++cursor;
    }
    if (cursor >= endPtr) {
      break;
    }
    const int centerRadius = nextInt(cursor, endPtr);
    const int ballRadius = nextInt(cursor, endPtr);
    const int coneDegrees = nextInt(cursor, endPtr);
    const double radiusRatio = double(centerRadius) * inverseBallRadius[ballRadius];
    const double cosineValue = cosineTable[coneDegrees];
    const double denominatorSquared =
        cosineValue * cosineValue +
        linearTermTable[coneDegrees] * radiusRatio +
        quadraticTermTable[coneDegrees] * radiusRatio * radiusRatio;
    const double contactRadius = double(ballRadius) * cosineValue *
                                 (radiusRatio + cosineValue) /
                                 std::sqrt(denominatorSquared);
    const int answer = int(contactRadius + 0.5);
    const int answerBytes = answerLength[answer];
    std::memcpy(outputBuffer + outputPos, answerText[answer], answerBytes);
    outputPos += answerBytes;
    if (outputPos >= size_t(flushBlockBytes)) {
      std::fwrite(outputBuffer, 1, outputPos, stdout);
      outputPos = 0;
    }
  }
```

The scan stops when `cursor` reaches `endPtr`. The writer flushes only when the block fills, so the hot loop performs no heap allocation.

## Complexity

The work is one formula evaluation per input line.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over all bytes | mapped file or one growable buffer |
| Formula | constant work per triple | three tables of 91 doubles |
| Output | one copy per answer | one 128 KiB block |

The input buffer dominates memory use.

| Measure | Big O |
|---|---|
| Time | O(I + L) for I input bytes and L lines |
| Space | O(I) |

A spin simulation needs many steps per speed and still only approximates the limit; this code needs one arithmetic expression per line.
