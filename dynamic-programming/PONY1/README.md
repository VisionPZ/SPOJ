# PONY1 — Help Dr Whooves (SPOJ)

https://www.spoj.com/problems/PONY1/

## Problem

You are given `C` cities and `R` bidirectional routes between pairs of cities.
Count how many distinct sets of the fewest extra routes connect all `C` cities together, modulo `999999937`.

Input starts with `T`, the number of test cases.
Each test case starts with `C` and `R` on one line, followed by `R` lines containing endpoints `Ai` and `Bi`.
Output one integer per test case on its own line.

This table lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Cities `C` | `1` to `1,000,000` |
| Routes `R` | `0` to `min(C, 100,000) - 1` |
| Modulus | `999,999,937` (prime) |
| Time limit | 100 ms |
| Source limit | 50,000 bytes |
| Memory limit | 1536 MB |

The statement places no blank lines between test cases.

Sample input:

```
4
4 0
3 1
1 2
5 4
1 2
2 3
3 4
2 5
7 6
2 3
3 4
2 4
5 6
6 7
7 5
```

Sample output:

```
16
2
1
63
```

## Idea

Group connected cities into islands (connected components), like tying linked beads onto the same string.
We track those groups with a timestamped disjoint-set union (DSU, a fast merge-and-find table).
Moon's formula (generalized Cayley counting) then counts spanning trees across those islands.

Each route costs nearly constant time, and untouched cities stay implicit at size `1`.
Scanning all `1,000,000` cities per test case wastes time whenever `R` is far smaller than `C`.
Stamping only touched cities skips isolated vertices completely.

## Why It Works

1. Connecting `k` separate components requires at least `k - 1` new routes.
   Fewer routes cannot form a single connected graph.
2. Any minimum set of `k - 1` added routes creates a tree on the `k` components.
   Choosing one real city in each component at each new route endpoint gives `s_i * s_j` choices for linking components `i` and `j`.
3. By Moon's theorem (a weighted form of Cayley's formula), the total number of valid trees is `C^(k - 2) * (s_1 * s_2 * ... * s_k)`.
4. When `k = 1`, zero routes are needed, so the answer is `1` with no modular inverse required.
5. Untouched cities each form a component of size `1`.
   They do not change the product `s_1 * s_2 * ... * s_k`, though they still count toward `k` and `C`.
6. Self-loops and duplicate routes merge equal roots, so they leave both `k` and component sizes unchanged.
7. Because `999,999,937^2 < 2^63`, every modular product fits in signed 64-bit arithmetic without overflow.

This table defines each term in the counting formula.

| Term | Meaning |
| --- | --- |
| `C` | Total number of cities in the test case |
| `k` | Number of connected components after adding all `R` routes |
| `s_i` | Number of cities inside component `i` |
| `sizeProduct` | Product of `s_i` over touched components modulo `999,999,937` |
| `modPower` | Binary exponentiation computing `C^(k - 2) mod 999,999,937` |

The formula depends only on `C` and the final component sizes.

This table traces the four sample cases through the formula.

| Case (`C R`) | `k` | Component sizes | `sizeProduct` | `C^(k - 2) mod M` | Output |
| --- | --- | --- | --- | --- | --- |
| `4 0` | 4 | `[1, 1, 1, 1]` | 1 | 16 | 16 |
| `3 1` | 2 | `[2, 1]` | 2 | 1 | 2 |
| `5 4` | 1 | `[5]` | 1 | 1 | 1 |
| `7 6` | 3 | `[1, 3, 3]` | 9 | 7 | 63 |

The fourth case has two triangles plus one isolated city, giving `7^1 * (1 * 3 * 3) = 63`.

## Code

Packed node array storing either a negative component size (for a root) or a parent index, plus a test-case stamp:

```nim
type
  CityNode = object
    parentOrSize: int32
    lastStamp: int32

var
  cityNodes: array[maxCities + 1, CityNode]
  touchedCities: seq[int32]
```

Each node takes 8 bytes and fits on one cache line.
Comparing `lastStamp` avoids clearing the full `1,000,000`-element array between cases.

Bulk input loading with doubling capacity and a digit scanner:

```nim
proc loadAllInput() =
  var capacity = readChunkBytes
  inputBuffer = newString(capacity)
  inputLength = 0
  while true:
    if inputLength + readChunkBytes > capacity:
      capacity = capacity * 2
      inputBuffer.setLen(capacity)
    let bytesRead = readBuffer(stdin, addr inputBuffer[inputLength], readChunkBytes)
    if bytesRead <= 0:
      break
    inputLength += bytesRead
  scanPos = 0

proc nextInt(): int32 {.inline.} =
  while scanPos < inputLength:
    let byteCode = int(inputBuffer[scanPos])
    if byteCode >= firstDigitCode and byteCode <= lastDigitCode:
      break
    inc scanPos
  if scanPos >= inputLength:
    return 0
  var parsedValue: int32 = 0
  while scanPos < inputLength:
    let byteCode = int(inputBuffer[scanPos])
    if byteCode < firstDigitCode or byteCode > lastDigitCode:
      break
    parsedValue = parsedValue * 10 + int32(byteCode - firstDigitCode)
    inc scanPos
  result = parsedValue
```

`loadAllInput` reads stdin in `256 KiB` chunks without per-line overhead.
`nextInt` skips spaces, tabs, blank lines, and line endings in one linear pass.

Lazy node activation and iterative union-find with path halving:

```nim
proc ensureCity(cityIndex: int32, caseStamp: int32) {.inline.} =
  if cityNodes[cityIndex].lastStamp != caseStamp:
    cityNodes[cityIndex].lastStamp = caseStamp
    cityNodes[cityIndex].parentOrSize = -1
    touchedCities.add(cityIndex)

proc findRoot(startCity: int32): int32 {.inline.} =
  var currentCity = startCity
  while true:
    let parentValue = cityNodes[currentCity].parentOrSize
    if parentValue < 0:
      return currentCity
    let grandParentValue = cityNodes[parentValue].parentOrSize
    if grandParentValue < 0:
      return parentValue
    cityNodes[currentCity].parentOrSize = grandParentValue
    currentCity = grandParentValue

proc unionCities(firstCity: int32, secondCity: int32): bool {.inline.} =
  var firstRoot = findRoot(firstCity)
  var secondRoot = findRoot(secondCity)
  if firstRoot == secondRoot:
    return false
  if cityNodes[firstRoot].parentOrSize > cityNodes[secondRoot].parentOrSize:
    let swapRoot = firstRoot
    firstRoot = secondRoot
    secondRoot = swapRoot
  cityNodes[firstRoot].parentOrSize += cityNodes[secondRoot].parentOrSize
  cityNodes[secondRoot].parentOrSize = firstRoot
  result = true
```

`ensureCity` initializes each touched vertex at most once per case and records it in `touchedCities`.
`findRoot` avoids recursion, so a `100,000`-city path uses constant stack space.
`unionCities` keeps the larger component as the root by comparing negative sizes.

Binary exponentiation modulo `999,999,937`:

```nim
proc modPower(initialBase: int64, initialExponent: int64): int64 =
  var powerResult: int64 = 1
  var baseValue = initialBase mod modulusValue
  var exponentValue = initialExponent
  while exponentValue > 0:
    if (exponentValue and 1) != 0:
      powerResult = (powerResult * baseValue) mod modulusValue
    baseValue = (baseValue * baseValue) mod modulusValue
    exponentValue = exponentValue shr 1
  result = powerResult
```

The loop runs at most 20 steps for any `C <= 1,000,000`.
Every multiplication stays below `10^18`, safely inside signed 64-bit integers.

Per-case driver and buffered output:

```nim
proc solveAll() =
  loadAllInput()
  let testCaseCount = nextInt()
  for caseIndex in 1..testCaseCount:
    let caseStamp = int32(caseIndex)
    let cityCount = nextInt()
    let routeCount = nextInt()
    touchedCities.setLen(0)
    var componentCount = cityCount
    for routeIndex in 1..routeCount:
      let firstCity = nextInt()
      let secondCity = nextInt()
      ensureCity(firstCity, caseStamp)
      ensureCity(secondCity, caseStamp)
      if unionCities(firstCity, secondCity):
        dec componentCount
    if componentCount <= 1:
      appendAnswer(1)
    else:
      var sizeProduct: int64 = 1
      for touchedIndex in 0..<touchedCities.len:
        let cityIndex = touchedCities[touchedIndex]
        let parentValue = cityNodes[cityIndex].parentOrSize
        if parentValue < 0:
          sizeProduct = (sizeProduct * int64(-parentValue)) mod modulusValue
      let wayCount = (sizeProduct * modPower(int64(cityCount), int64(componentCount - 2))) mod modulusValue
      appendAnswer(wayCount)
  flushOutput()
```

Checking `componentCount <= 1` prevents negative exponents when all cities connect.
Iterating `touchedCities` multiplies each root's size once, ignoring isolated cities of size `1`.

## Complexity

This table summarizes the time and space cost per phase for one test case.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan | `O(input bytes)` | `O(input bytes)` |
| Lazy DSU merges | `O(R * alpha(C))` | `O(maxCities)` shared |
| Component product | `O(R)` | `O(R)` touched list |
| Modular power | `O(log C)` | `O(1)` |
| Output buffer | `O(1)` per case | `O(flushBlockBytes)` |
| Total per case | `O(R * alpha(C) + log C)` | `O(maxCities)` total |

Here `alpha(C)` is the inverse Ackermann function (at most `4` for `C <= 1,000,000`).
A naive reset over all `C` cities takes `O(C + R)` per case, failing on sparse cases with `C = 1,000,000`.
Sparse timestamped DSU keeps runtime proportional to the edges read.
