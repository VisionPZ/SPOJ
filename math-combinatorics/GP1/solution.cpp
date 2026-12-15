#include <cstdio>

using u64 = unsigned long long;
using u128 = unsigned __int128;

static bool power_le(u128 base, int exp, u128 cap) {
  u128 value = 1;
  for (int i = 0; i < exp; i++) {
    if (value > cap / base) return false;
    value *= base;
  }
  return value <= cap;
}

static u64 kth_root(u64 q, int k) {
  u64 lo = 1;
  u64 hi = q;
  u64 best = 1;
  while (lo <= hi) {
    u64 mid = lo + (hi - lo) / 2;
    if (power_le(mid, k, q)) {
      best = mid;
      lo = mid + 1;
    } else {
      hi = mid - 1;
    }
  }
  return best;
}

static bool power_equals(u64 base, int exp, u64 target) {
  u128 value = 1;
  for (int i = 0; i < exp; i++) {
    if (value > (u128)target / base) return false;
    value *= base;
  }
  return value == target;
}

static bool series_ok(u64 a, u64 r, u64 n, u64 third_last, u64 sum) {
  u128 term = a;
  u128 total = 0;
  for (u64 i = 0; i < n; i++) {
    total += term;
    if (total > sum) return false;
    if (i == n - 3 && term != third_last) return false;
    if (i + 1 < n) {
      if (term != 0 && (u128)r > (u128)sum / term) return false;
      term *= r;
    }
  }
  return total == sum;
}

int main() {
  int case_count;
  if (std::scanf("%d", &case_count) != 1) return 0;
  while (case_count-- > 0) {
    u64 third, third_last, sum;
    if (std::scanf("%llu %llu %llu", &third, &third_last, &sum) != 3) return 0;
    u64 n = 0;
    u64 a = 0;
    u64 r = 0;
    bool found = false;
    if (third == third_last && third != 0 && sum % third == 0) {
      u64 candidate = sum / third;
      if (candidate >= 6) {
        n = candidate;
        a = third;
        r = 1;
        found = true;
      }
    }
    if (!found && third == 0 && third_last == 0) {
      n = 6;
      a = sum;
      r = 0;
      found = true;
    }
    if (!found && third != 0 && third_last >= third && third_last % third == 0) {
      u64 q = third_last / third;
      if (q >= 2) {
        for (int k = 1; k <= 63 && !found; k++) {
          u64 root = kth_root(q, k);
          if (root < 2 || !power_equals(root, k, q)) continue;
          u128 square = (u128)root * root;
          if ((u128)third % square != 0) continue;
          u64 base = (u64)((u128)third / square);
          if (base == 0) continue;
          u64 length = (u64)k + 5;
          if (series_ok(base, root, length, third_last, sum)) {
            n = length;
            a = base;
            r = root;
            found = true;
          }
        }
      }
    }
    if (!found) {
      n = 6;
      a = third;
      r = 1;
    }
    std::printf("%llu\n", n);
    u64 term = a;
    for (u64 i = 0; i < n; i++) {
      std::printf(i == 0 ? "%llu" : " %llu", term);
      if (i + 1 < n) term *= r;
    }
    std::printf("\n");
  }
  return 0;
}
