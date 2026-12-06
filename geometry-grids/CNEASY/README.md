# CNEASY — CN Tower (Easy) (SPOJ)

<https://www.spoj.com/problems/CNEASY>

## Problem

Christy stands in a rotating restaurant and must photograph all landmarks outside the window. Each landmark is at a known compass angle (0 = north, 90 = east). The restaurant rotates 360° in 72 minutes. Christy picks her starting angle for free, then the restaurant rotates. Find the minimum seconds needed for the rotation to bring every landmark into view at least once.

**Input:** An integer t for test cases, then per case: n (2 ≤ n ≤ 1000) and n lines each holding a name (≤ 40 letters) and an angle d (0 ≤ d < 360, up to 2 decimal places).

**Output:** One integer per test case: the ceiling of the required seconds.

| Constraint | Value |
|---|---|
| Landmarks per case | 2 ≤ n ≤ 1000 |
| Angle range | 0 ≤ d < 360 |
| Angle precision | 0.01° (hundredths) |
| Rotation rate | 12 s per degree |
| Time limit | 1 s |
| Source limit | 50000 B |

### Sample

```
1
5
CasaLoma 231.0
OntarioParliament 123.0
SkyDome 75.0
RoyalYorkHotel 340.0
PearsonAirport 165.0
```

Output: `3012`

## Idea

Imagine marking all landmark angles on a circular clock face. Christy can place her camera anywhere on the circle for free, and the clock face turns at a fixed rate. She needs to see every mark. The shortest rotation covers every angle except the *largest empty arc* between two adjacent marks. She points into the middle of that arc, and the restaurant rotates through the rest of the circle.

The algorithm sorts the angles, measures each gap between consecutive sorted positions (including the wrap-around gap back to the start), finds the biggest gap, subtracts it from 360°, multiplies by 12 seconds per degree, and rounds up.

## Why It Works

The key fact: the restaurant rotates at a fixed speed and Christy chooses where on the circle to start. She will see every landmark once the restaurant has rotated far enough that every angle between her starting point and her ending point holds at least one landmark's direction. The rotation that does not need to cover the largest empty arc.

| Term | Meaning |
|---|---|
| d × 100 | Convert angle to integer hundredths of a degree (0–35999) |
| 36000 | Full circle in hundredths of a degree |
| Gap(i, j) | (angles[j] − angles[i]) for sorted positions |
| Wrap gap | (angles[0] + 36000) − angles[n−1] |
| Max gap | Largest consecutive gap between sorted angles (circular) |
| Span | 36000 − max_gap (hundredths of a degree to rotate through) |
| Time | ceil(span × 12 / 100) seconds |

**Worked example:** Sample angles in hundredths: 7500, 12300, 16500, 23100, 34000.
- Gaps: 4800, 4200, 6600, 10900, 9500 (wrap).
- Max gap: 10900 (between 231.00° and 340.00°).
- Span: 36000 − 10900 = 25100.
- Time: ceil(25100 × 12 / 100) = ceil(3012.0) = 3012. ✓

The ceiling matters for non-integer times. Rounding up with `(product + 99) / 100` handles every case exactly because the span is an integer count of hundredths.

## Code

```c
int cmp(const void *left, const void *right) {
    return *(int*)left - *(int*)right;
}
```
Comparison function for qsort. Subtracts two integers to get the sort order.

```c
int main() {
    int testCount;
    scanf("%d", &testCount);
    while (testCount--) {
        int landmarkCount;
        scanf("%d", &landmarkCount);
        int angles[1000];
        for (int i = 0; i < landmarkCount; ++i) {
            char name[41];
            double degree;
            scanf("%s %lf", name, &degree);
            angles[i] = (int)(degree * 100.0 + 0.5);
        }
```
Reads each test case. Discards the landmark name (not needed). Converts the angle to an integer count of hundredths with `+ 0.5` for correct rounding.

```c
        qsort(angles, landmarkCount, sizeof(int), cmp);
```
Sorts angles so consecutive entries in the array are adjacent on the circle.

```c
        int maxGap = 0;
        for (int i = 1; i < landmarkCount; ++i) {
            int gap = angles[i] - angles[i - 1];
            if (gap > maxGap) {
                maxGap = gap;
            }
        }
```
Measures each gap between consecutive sorted angles. Tracks the largest one.

```c
        int wrapGap = (angles[0] + 36000) - angles[landmarkCount - 1];
        if (wrapGap > maxGap) {
            maxGap = wrapGap;
        }
```
Measures the gap that wraps around the circle: from the last angle back to the first, going through 360° (36000 hundredths).

```c
        int span = 36000 - maxGap;
        int answer = (span * 12 + 99) / 100;
        printf("%d\n", answer);
```
Subtracts the largest gap from the full circle to get the rotation span. Multiplies by 12 seconds per degree, divides by 100 to convert from hundredths to degrees, and adds 99 before dividing to implement ceiling.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(n) | O(n) |
| Sort | O(n log n) | O(1) |
| Scan gaps | O(n) | O(1) |
| **Total** | **O(n log n)** | **O(n)** |

n ≤ 1000, so even an O(n²) algorithm would pass. The sort dominates for the largest case. The naive alternative — checking every possible starting point — would be O(n²) and would still run well within any reasonable time limit, but sorting is simpler and scales easily.