# NEWH — New Horizons (SPOJ)

https://www.spoj.com/problems/NEWH/

## Problem

Given a spherical planet, an observer, and surface objects, output the names of all objects whose tops clear the horizon. Print visible names alphabetically, one per line.

Input gives the planet diameter on line one, then the throne height, latitude, and longitude on line two. Each remaining line gives an object height, latitude, longitude, and name until end of input. Fields use one space between values, and object names may contain spaces and letters.

The table below summarizes the input contract and judge limits.

| Field | Range or rule |
| --- | --- |
| Diameter and heights | Decimal floating-point distances in flipper lengths |
| Latitude | Degrees from `-90` to `+90` |
| Longitude | Degrees from `0` to `360` |
| Object names | Alphabetic characters and spaces, sorted alphabetically |
| Judge time limit | `1000 ms` |
| Source size limit | `50000` bytes |
| Memory limit | `1536 MB` |

Each distance and angle uses decimal digits with an optional sign and decimal point.

Sample input:

```text
20000.0
100.0 45.0 100.0
2.0 46.0 99.0 Cat
20.0 -45.0 260.0 House
5.0 45.1 100.2 Blueberry Bush
```

Sample output:

```text
Blueberry Bush
Cat
```

## Idea

Picture two lighthouses on a curved ocean: their tops can see each other if their horizon circles overlap or touch.

Convert each height to its horizon angle, then compare the sum of those two angles against the central angle between the two locations. Filter objects in one linear pass in `O(1)` time per object, and sort only the visible name slices in `O(k log k)` time.

Building a 3D line-of-sight model or testing every object against every other object is unnecessary because objects never block each other. One angle check per object decides visibility directly.

## Why It Works

1. A line tangent to a sphere of radius `R` from height `h` forms a right triangle with hypotenuse `R + h` and leg `R`.
2. That triangle fixes the horizon angle `alpha` between the center-to-object ray and the center-to-tangent ray: `cos(alpha) = R / (R + h)`.
3. Two tops miss the sphere interior iff their central angle `theta` satisfies `theta <= alpha1 + alpha2`.
4. When `h <= R`, `arctan(sqrt((h / R) * (2 + h / R)))` avoids the cancellation inside `arccos(R / (R + h))` for tiny heights.
5. When `h > R`, `arccos((R / h) / (1 + R / h))` stays well-conditioned and avoids overflow on large heights.
6. The half-angle expressions for `sin^2(theta / 2)` and `cos^2(theta / 2)` both sum non-negative terms, so `arctan2` keeps full precision near both `0` and `pi`.
7. Setting `cos(lat) = 0` at poles and folding `|lon1 - lon2|` into `[0, 180]` prevents rounding drift.

The table below lists each term in the visibility check.

| Symbol | Meaning |
| --- | --- |
| `R` | Planet radius, equal to `diameter / 2` |
| `alpha1` | Horizon angle of the throne top from height `throneHeight` |
| `alpha2` | Horizon angle of an object top from height `objectHeight` |
| `theta` | Central angle between throne and object on the sphere |
| `tol` | Relative rounding guard (`1e-12`) for tangent boundary cases |

Scaling the tolerance by `halfHorizonSum` keeps `0 <= 0` exact when both heights equal zero.

For the sample, `R = 10000.0` and `alpha1 = 0.140836` radians (`8.0693` degrees).

| Object | Height | `(lat, lon)` | `alpha2` | `(alpha1 + alpha2) / 2` | `theta / 2` | Visible |
| --- | --- | --- | --- | --- | --- | --- |
| `Cat` | `2.0` | `(46.0, 99.0)` | `0.019998` | `0.080417` | `0.010657` | yes |
| `House` | `20.0` | `(-45.0, 260.0)` | `0.063193` | `0.102014` | `1.447698` | no |
| `Blueberry Bush` | `5.0` | `(45.1, 100.2)` | `0.031616` | `0.086226` | `0.001511` | yes |

Sorting the two visible names produces `Blueberry Bush` followed by `Cat`.

## Code

Bulk input and float scanner — reads all of standard input into one string and parses floats in place with `strtod`.

```nim
proc readAllStdin(): string =
  var buffer = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes + readChunkBytes > buffer.len:
      buffer.setLen(buffer.len * 2)
    let bytesRead = stdin.readBuffer(addr buffer[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
  buffer.setLen(totalBytes)
  return buffer
```

The doubling loop avoids per-line syscalls and runs in `O(B)` total time for `B` input bytes.

Name slice reader — records `(startIndex, nameLength)` directly inside `inputData` without copying strings.

```nim
proc readNameSlice(text: string, scanPos: var int): NameSlice =
  skipHorizontalSpace(text, scanPos)
  let startIndex = scanPos
  while scanPos < text.len and text[scanPos] != '\n' and text[scanPos] != '\r':
    inc scanPos
  var endIndex = scanPos
  while endIndex > startIndex and isSpaceOrTab(text[endIndex - 1]):
    dec endIndex
  if scanPos < text.len and text[scanPos] == '\r':
    inc scanPos
  if scanPos < text.len and text[scanPos] == '\n':
    inc scanPos
  result.startIndex = startIndex
  result.nameLength = endIndex - startIndex
```

Trimming `\r`, spaces, and tabs handles CRLF endings and trailing whitespace cleanly. Cost is linear in line length.

Horizon angle — switches between `arctan` and `arccos` at `height == radius` to prevent cancellation and overflow.

```nim
proc computeHorizonAngle(height, radius: float64): float64 =
  if height <= 0.0:
    return 0.0
  if radius <= 0.0:
    return PI * 0.5
  if height <= radius:
    let heightRatio = height / radius
    return arctan(sqrt(heightRatio * (2.0 + heightRatio)))
  let invRatio = radius / height
  return arccos(invRatio / (1.0 + invRatio))
```

Negative or zero heights return `0.0`, and zero radius returns `PI / 2`. Cost is `O(1)`.

Half central angle — computes both `sin^2(theta / 2)` and `cos^2(theta / 2)` as sums of non-negative terms.

```nim
proc computeHalfCentralAngle(
  throneLat, throneLon, throneCosLat, objectLat, objectLon: float64
): float64 =
  let objectCosLat = if abs(objectLat) == rightAngleDeg: 0.0 else: cos(objectLat * degToRad)
  let deltaLat = abs(objectLat - throneLat)
  let sinHalfLat = if deltaLat == halfCircleDeg: 1.0 else: sin(deltaLat * halfDegToRad)
  let sumLat = abs(throneLat + objectLat)
  let sinSumHalfLat = if sumLat == halfCircleDeg: 1.0 else: sin(sumLat * halfDegToRad)
  let deltaLon = normalizeDeltaLon(throneLon, objectLon)
  let sinHalfLon = if deltaLon == halfCircleDeg: 1.0 else: sin(deltaLon * halfDegToRad)
  let cosHalfLon = if deltaLon == halfCircleDeg: 0.0 else: cos(deltaLon * halfDegToRad)
  let cosProduct = throneCosLat * objectCosLat
  let sinHalfSq = sinHalfLat * sinHalfLat + cosProduct * sinHalfLon * sinHalfLon
  let cosHalfSq = sinSumHalfLat * sinSumHalfLat + cosProduct * cosHalfLon * cosHalfLon
  return arctan2(sqrt(sinHalfSq), sqrt(cosHalfSq))
```

Exact branches at `90` and `180` degrees prevent floating-point noise at poles and opposite meridians. Cost is `O(1)`.

Slice comparison and buffered driver — sorts visible slices by byte order in `inputData` and writes blocks of `flushBlockBytes`.

```nim
proc compareSlices(leftSlice, rightSlice: NameSlice): int =
  let sharedLen = min(leftSlice.nameLength, rightSlice.nameLength)
  for offset in 0 ..< sharedLen:
    let leftByte = ord(inputData[leftSlice.startIndex + offset])
    let rightByte = ord(inputData[rightSlice.startIndex + offset])
    if leftByte != rightByte:
      return leftByte - rightByte
  return leftSlice.nameLength - rightSlice.nameLength
```

Comparing bytes in place avoids allocating a separate string per visible object. Cost is proportional to the shared prefix length.

```nim
  var visibleSlices: seq[NameSlice] = @[]
  while true:
    let objectHeight = readFloat(inputData, scanPos, ok)
    if not ok:
      break
    let objectLat = readFloat(inputData, scanPos, ok)
    if not ok:
      break
    let objectLon = readFloat(inputData, scanPos, ok)
    if not ok:
      break
    let nameSlice = readNameSlice(inputData, scanPos)
    let objectHorizon = computeHorizonAngle(objectHeight, planetRadius)
    let halfHorizonSum = (throneHorizon + objectHorizon) * 0.5
    let halfCentralAngle = computeHalfCentralAngle(
      throneLat, throneLon, throneCosLat, objectLat, objectLon
    )
    if halfCentralAngle <= halfHorizonSum * (1.0 + horizonTolerance):
      visibleSlices.add(nameSlice)
  if visibleSlices.len > 1:
    visibleSlices.sort(compareSlices)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for idx in 0 ..< visibleSlices.len:
    appendSliceLine(outputBuffer, visibleSlices[idx])
    flushIfNeeded(outputBuffer, false)
  flushIfNeeded(outputBuffer, true)
```

The driver streams objects in one pass, keeps only visible slices, sorts them, and flushes output in `256 KiB` blocks with a final flush.

## Complexity

Let `B` be input bytes, `N` be object count, `K` be visible object count, and `L` be average name length.

The table below gives time and space cost per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input buffer | `O(B)` | `O(B)` |
| Parse and filter objects | `O(B + N)` | `O(K)` |
| Sort visible name slices | `O(K log K * L)` worst, near `O(K log K)` typical | `O(log K)` |
| Buffered output write | `O(K * L)` | `O(min(B, 256 KiB))` |
| Total | `O(B + K * L * log K)` | `O(B)` |

Because `K <= N` and hidden names never enter the sort array, sorting costs far less than copying and sorting all `N` input records.
