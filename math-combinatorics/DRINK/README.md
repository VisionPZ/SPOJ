# DRINK - Drink, on Ice (SPOJ)

<https://www.spoj.com/problems/DRINK/>

## Problem

Water of mass `mw` at temperature `tw` is mixed with ice of mass `mi` at temperature `ti` in a closed system and left to reach equilibrium. Report the final mass of ice, mass of water and temperature, each rounded to one decimal.

| item | bound |
|---|---|
| water mass `mw` | non-negative |
| ice mass `mi` | non-negative, `mw + mi > 0` |
| water temperature `tw` | `0 <= tw < 100` |
| ice temperature `ti` | `-30 < ti <= 0` |
| sentinel | four zeroes |
| time limit | 1 s |
| source limit | 50000 B |

Constants: `cw = 4.19 J/(g*K)`, `ci = 2.09 J/(g*K)`, `em = 335 J/g`.

Sample:

```
100 20 50 -10
100 22 0  0
100 35 25 -10.5
10  90 25 -28
0 0 0 0
```

Output:

```
0.0 g of ice and 120.0 g of water at 27.5 C
22.0 g of ice and 100.0 g of water at 0.0 C
6.0 g of ice and 129.0 g of water at 0.0 C
100.0 g of ice and 0.0 g of water at -4.2 C
```

## Idea

Measure every thermal energy relative to water at 0 C: one gram of water at `T` holds `cw*T`, one gram of ice at `T` holds `ci*T - em` because melting costs `em`. The initial mixture therefore holds

```
E = mw*cw*tw + mi*(ci*ti - em)
```

and a closed system keeps `E`. The final state is the unique equilibrium whose energy equals `E`, so the answer is read off the three pieces of the energy curve: all water above zero, an ice/water mixture at zero, or all ice below zero.

## Why It Works

1. Energy per gram is continuous and strictly increasing in temperature: `cw*T` for water (`T >= 0`), `ci*T - em` for ice (`T <= 0`), with the flat melting plateau of length `em` at `T = 0`.
2. The plateau covers energies from `-M*em` (all ice) to `0` (all water), where `M = mw + mi`, so the total energy decides the regime: `E >= 0` means every gram ends as water, `-M*em <= E < 0` means a mixture at 0 C, and `E < -M*em` means every gram ends as ice.
3. In the first regime `T = E/(M*cw)`; in the plateau `ice = -E/em` and `water = M - ice`; in the last regime `T = (E + M*em)/(M*ci)`.
4. Rounding is done once by `printf("%.1f")`; a temperature within `1e-9` of zero is normalized so an exact boundary never prints `-0.0`.

## Code

```cpp
    const double total = mw + mi;
    const double energy = mw * cw * tw + mi * (ci * ti - em);
```

```cpp
    } else if (energy >= -total * em) {
      ice = -energy / em;
      water = total - ice;
      temp = 0.0;
    } else {
      ice = total;
      water = 0.0;
      temp = (energy + total * em) / (total * ci);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(1) | O(1) |
| whole input | O(cases) | O(1) |
