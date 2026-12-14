# SQUAREV1 - Square (SPOJ)

<https://www.spoj.com/problems/SQUAREV1/>

## Problem

Count the number R of presentations of N in the form A×A + B×B with A and B positive integers including zero, where 1×1 + 2×2 and 2×2 + 1×1 are the same presentation. The input is up to fifty tests, each one positive integer N < 10^9, with no test count: values are read until EOF. For each N print R.

| item | bound |
|---|---|
| tests | up to 50, one integer each |
| N | 1 to 999999999 |
| source | 300 bytes |

Sample:

```
5
7
986244509
```

Output:

```
1
0
2
```

## Idea

Every unordered pair (A, B) with A ≤ B satisfies 2A² ≤ A² + B² = N, so A only ranges from 0 to sqrt(N/2). For each A the remainder N - A² fixes B, so B is an integer square root away:

```cpp
int r=n-a*a,b=sqrt(r);while(b*b>r)b--;while((b+1)*(b+1)<=r)b++;if(b*b==r&&b>=a)c++;
```

The double square root is only a starting guess; the two exact loops move B to the true integer square root, so no floating-point rounding can decide a case.

## Why It Works

1. For a fixed A, B² = N - A² has at most one non-negative solution B, so testing the remainder for an exact square finds every pair with that A at most once.
2. Restricting to A ≤ B (implied by 2A² ≤ N) removes the double count of (A, B) and (B, A), matching the statement that 1×1 + 2×2 and 2×2 + 1×1 are not different.
3. A and B may be zero: A = 0 is included, and B = 0 only occurs for N = 0, which the same loop handles.
4. The input has no leading test count, so each value is processed as it arrives until EOF:

```cpp
int main(){int n;while(scanf("%d",&n)==1){
```

N < 10^9 fits in a signed 32-bit int, and 2A² stays below 2^31 for every A the loop reaches.

## Code

```cpp
#include <cstdio>
#include <cmath>
int main(){int n;while(scanf("%d",&n)==1){int c=0;for(int a=0;2*a*a<=n;a++){int r=n-a*a,b=sqrt(r);while(b*b>r)b--;while((b+1)*(b+1)<=r)b++;if(b*b==r&&b>=a)c++;}printf("%d\n",c);}}
```

## Complexity

| phase | time | space |
|---|---|---|
| one test | O(sqrt N) | O(1) |
| fifty tests | O(50 sqrt N), about 1.1 million iterations | O(1) |
