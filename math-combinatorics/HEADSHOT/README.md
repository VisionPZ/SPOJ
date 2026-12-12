# HEADSHOT - Headshot (SPOJ)

<https://www.spoj.com/problems/HEADSHOT/>

## Problem

A revolver cylinder has n chambers arranged in a circle, each empty (`0`) or loaded (`1`). Your friend rotated the cylinder, put the gun to his head and pulled the trigger: you heard a click, so the chamber under the hammer was empty. Now you may either pull the trigger immediately or rotate the cylinder randomly first. Decide which choice makes you less likely to be shot.

| item | bound |
|---|---|
| n | 2 to 100 |
| chambers | at least one `0` |

Input `0011` gives `EQUAL`, `0111` gives `ROTATE`, `000111` gives `SHOOT`.

## Idea

After the click, the empty chamber that just fired is uniformly random among all empty chambers. Pulling immediately fires the next chamber, so the shot probability is `(empty chambers followed by a loaded one) / (empty chambers)`. Rotating makes every chamber equally likely, so the shot probability is `(loaded chambers) / n`. Compare the two fractions by cross-multiplication, which is exact in integers.

## Why It Works

1. Conditioning on the observed click leaves only rotations whose fired chamber was empty, and each of those is equally likely.
2. Immediate pull: exactly the empty chambers followed by a `1` are fatal, out of all empty chambers.
3. Random rotation: exactly the loaded chambers are fatal, out of n.
4. Comparing `a/b` with `c/d` for positive denominators is equivalent to comparing `a*d` with `c*b`, so no floating point is needed.

| term | meaning |
|---|---|
| `empty` | number of `0` chambers |
| `loaded` | number of `1` chambers |
| `loadedAfterEmpty` | `0` chambers whose clockwise neighbour is `1` |

## Code

```cpp
  int loadedAfterEmpty = 0;
  for (int index = 0; index < length; index++) {
    if (chambers[index] == '0' && chambers[(index + 1) % length] == '1') loadedAfterEmpty++;
  }
```

```cpp
  if (immediate < rotated) std::printf("SHOOT\n");
  else if (immediate > rotated) std::printf("ROTATE\n");
  else std::printf("EQUAL\n");
```

## Complexity

| phase | time | space |
|---|---|---|
| one input | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the string length |
| space | O(1) |
