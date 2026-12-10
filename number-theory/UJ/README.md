# UJ — Uncle Jack (SPOJ)

<https://www.spoj.com/problems/UJ/>

## Problem

Count how many ways D distinct CDs can be handed out to N nephews when each CD goes to exactly one nephew and a nephew may receive none. Input is many lines of `N D`, ended by `0 0`; print N^D for each line, because every CD chooses among the same N nephews independently.

| Item | Bound |
|---|---|
| N, number of nephews | 1 to 1000 |
| D, number of CDs | 0 to 2500 |
| Input cases | unbounded, terminated by `0 0` |
| Judge limits | 1 s, 1536 MB, 512 B source |

Sample:

```
Input:
1 20
3 10
0 0

Output:
1
59049
```

## Idea

Think of each CD as a ball and each nephew as a labelled box. Every ball picks one box on its own, so the total is N × N × … × N, D times: N^D.

The largest answer, 1000^2500, has 7501 digits, so no 64-bit integer can hold it. The program keeps a big number as limbs in base 10^9 (each limb is nine decimal digits) and multiplies by N once per CD. That costs O(D × M) limb operations for a case with M limbs, where M grows by about one limb per nine result digits.

Exponentiation by squaring would use fewer multiplications for huge D, but each of its multiplications is full-size times full-size. Multiplying by a single small N stays linear in the limb count, which wins at D ≤ 2500. The 512-byte source cap also rewards the short loop.

## Why It Works

1. **Independent choices.** Each CD faces the same N nephews and does not affect the others, so the product rule gives N^D.
2. **Base 10^9 limbs.** A limb holds 0 to 999,999,999. Multiplying a limb by N ≤ 1000 and adding a carry stays below 10^9 × 10^3 + 10^9, which fits a 64-bit integer.
3. **Carry propagation.** After each limb the remainder stays in the limb and the quotient moves to the next one. A final carry becomes a new most significant limb.
4. **Printing.** The top limb prints with `%d`; every lower limb prints with `%09d`, so inner zeros keep their nine positions.

Worked example, N = 3, D = 4:

| Step | Limbs (least significant first) | Value |
|---|---|---|
| Start | 1 | 1 |
| ×3 | 3 | 3 |
| ×3 | 9 | 9 |
| ×3 | 27 | 27 |
| ×3 | 81 | 81 |

## Code

The whole program is 448 bytes, under the judge's 512-byte source cap.

```cpp
int parts[840],nephewCount,cdCount,partCount;
int main(){
while(~scanf("%d%d",&nephewCount,&cdCount)&&(nephewCount|cdCount)){
```

`parts` holds the limbs of the current answer, least significant first. 840 limbs cover 7501 digits with room to spare. `~scanf(...)` is false only at end of file, and `nephewCount|cdCount` is zero only on the `0 0` terminator, so a missing terminator still ends the loop.

```cpp
parts[0]=partCount=1;
while(cdCount--){
long long carry=0;
for(int i=0;i<partCount;i++){
carry+=1LL*parts[i]*nephewCount;
parts[i]=carry%1000000000;
carry/=1000000000;
}
if(carry)parts[partCount++]=carry;
}
```

Each pass multiplies the whole number by N. The 64-bit `carry` collects the limb product plus the previous carry, stores the low nine digits, and keeps the rest. The loop runs D times, and D = 0 leaves the answer at 1.

```cpp
printf("%d",parts[--partCount]);
while(partCount--)printf("%09d",parts[partCount]);
puts("");
```

`--partCount` moves from the count to the top index and prints it bare. The second loop walks down; the test `partCount--` stops at index 0, and each lower limb prints zero-padded to nine digits.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and multiply | O(D × M) per case | O(M) limbs |
| Print | O(M × 9) digits | O(1) beyond the limbs |

Overall: O(D × M) time per case with M ≤ 834 limbs, and O(M) space. A case at the statement maximum touches about two million limb operations, well inside the 1-second limit.
