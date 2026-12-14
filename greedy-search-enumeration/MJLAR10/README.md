## Problem

The Princess holds three cards and the Prince holds two from a 52-card deck. The servant deals one more card to the Prince. In each round both players show a card, the higher card wins the round, and the match is best of three. Find the lowest card for the Prince that guarantees he wins the match no matter how badly he plays, or `-1` if no card does.

## Idea

Sort the Princess's three cards. For each unused card `z` from 1 to 52, form the Prince's hand with `z` and compute the maximum number of rounds the Princess can win: the maximum matching between her cards and the Prince's cards, where one of her cards can only be matched to a strictly lower Prince card. The Prince is safe exactly when this maximum is at most one. The first safe `z` is the answer.

## Why It Works

The Prince wins the match if and only if the Princess wins at most one round. Any fixed matching of her cards to his can be played by her whatever order the Prince uses, so her best possible number of round wins is exactly the maximum matching. If it is two or more, some order of the Prince lets her take two rounds and he can lose. If it is at most one, no order of his can lose the match.

## Code

```cpp
        int princess[3] = {a, b, c};
        std::sort(princess, princess + 3);
```

```cpp
            int wins = 0;
            int i = 0;
            for (int j = 0; j < 3 && i < 3; ++j) {
                while (i < 3 && princess[i] <= prince[j]) {
                    ++i;
                }
                if (i < 3) {
                    ++wins;
                    ++i;
                }
            }
            if (wins <= 1) {
                answer = z;
                break;
            }
```

## Complexity

At most 52 candidate cards are checked per test case, each with a three-card sort and a three-round scan, so the time per test case is O(52) and the extra memory is O(1).
