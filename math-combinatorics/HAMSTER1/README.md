# HAMSTER1 - Flying Hamster (SPOJ)

<https://www.spoj.com/problems/HAMSTER1/>

## Problem

A hamster is launched from height 0 at speed V0 with no air friction (g = 10). After a flight of horizontal distance X and peak height Y it scores K1*X + K2*Y. For each test print the throw angle in radians that maximizes the score, and the score itself, both with three decimals.

| item | bound |
|---|---|
| tests t | up to 10000 |
| V0 | 1 to 100 |
| K1, K2 | 0 to 1000, K1 + K2 > 0 |

Sample:

```
3
10 10 0
10 0 10
10 10 10
```

Output:

```
0.785 100.000
1.571 50.000
0.908 128.078
```

## Idea

With g = 10 the flight is X = V0^2*sin(2θ)/10 and Y = V0^2*sin²θ/20. Writing φ = 2θ, the score becomes (V0^2/10)*(K1*sin φ + (K2/4)*(1 - cos φ)), a single sinusoid of amplitude R = sqrt(K1² + K2²/16) plus the constant K2/4. Its peak is at φ = atan2(K1, -K2/4), so θ = φ/2 and the score is (V0^2/10)*(K2/4 + R).

## Why It Works

1. Projectile motion with no friction gives X = V0²*sin(2θ)/g and Y = V0²*sin²θ/(2g); with g = 10 both are fixed functions of θ.
2. Substituting φ = 2θ and sin²θ = (1 - cos φ)/2 turns the score into K1*sin φ + (K2/4)*(1 - cos φ), a sinusoid on φ in [0, π].
3. The bracket K1*sin φ - (K2/4)*cos φ equals R*sin(φ - δ) with R = sqrt(K1² + K2²/16) and δ = atan2(K2/4, K1); π/2 + δ lies inside [0, π], so the maximum R is attained, not clipped at an endpoint.
4. atan2(K1, -K2/4) = π/2 + δ, and the endpoints give at most 0 and K2/2, both below K2/4 + R unless K1 = 0, where the formula yields φ = π exactly.
5. K2 = 0 gives φ = π/2 (45°), K1 = 0 gives φ = π (straight up), and K1 + K2 > 0 keeps atan2 away from the undefined (0, 0).

| term | meaning |
|---|---|
| `φ` | twice the throw angle, 2θ |
| `R` | amplitude sqrt(K1² + K2²/16) |

## Code

```cpp
        const double angle = 0.5 * std::atan2(k1, -k2 / 4.0);
```

```cpp
        const double points =
            speedSquared / 10.0 * (k2 / 4.0 + std::sqrt(k1 * k1 + k2 * k2 / 16.0));
```

## Complexity

| phase | time | space |
|---|---|---|
| one test | O(1) | O(1) |
| all tests | O(t) | O(1) |

Every test needs one atan2, one sqrt and one printf, so the running time is linear in the input size with a constant footprint.
