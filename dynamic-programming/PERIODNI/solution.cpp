#include <algorithm>
#include <cstdio>
#include <vector>

static const long long MOD = 1000000007LL;

static long long modPow(long long base, long long exponent) {
  long long result = 1;
  while (exponent > 0) {
    if (exponent & 1) {
      result = result * base % MOD;
    }
    base = base * base % MOD;
    exponent >>= 1;
  }
  return result;
}

int main() {
  int n = 0;
  int k = 0;
  if (std::scanf("%d %d", &n, &k) != 2) {
    return 0;
  }
  std::vector<int> height(n);
  for (int i = 0; i < n; ++i) {
    if (std::scanf("%d", &height[i]) != 1) {
      return 0;
    }
  }

  int limit = std::max(n, k);
  std::vector<long long> fact(limit + 1, 1);
  std::vector<long long> invFact(limit + 1, 1);
  for (int i = 1; i <= limit; ++i) {
    fact[i] = fact[i - 1] * i % MOD;
  }
  invFact[limit] = modPow(fact[limit], MOD - 2);
  for (int i = limit; i > 0; --i) {
    invFact[i - 1] = invFact[i] * i % MOD;
  }
  auto chooseSmall = [&](int a, int b) -> long long {
    if (b < 0 || b > a) {
      return 0;
    }
    return fact[a] * invFact[b] % MOD * invFact[a - b] % MOD;
  };

  std::vector<int> parent(n, -1);
  std::vector<int> leftChild(n, -1);
  std::vector<int> rightChild(n, -1);
  std::vector<int> stack;
  stack.reserve(n);
  for (int i = 0; i < n; ++i) {
    int last = -1;
    while (!stack.empty() && height[stack.back()] > height[i]) {
      last = stack.back();
      stack.pop_back();
    }
    if (!stack.empty()) {
      rightChild[stack.back()] = i;
      parent[i] = stack.back();
    }
    if (last != -1) {
      leftChild[i] = last;
      parent[last] = i;
    }
    stack.push_back(i);
  }
  int root = stack.front();

  std::vector<int> order;
  order.reserve(n);
  std::vector<int> pending;
  pending.push_back(root);
  while (!pending.empty()) {
    int u = pending.back();
    pending.pop_back();
    order.push_back(u);
    if (leftChild[u] != -1) {
      pending.push_back(leftChild[u]);
    }
    if (rightChild[u] != -1) {
      pending.push_back(rightChild[u]);
    }
  }
  std::reverse(order.begin(), order.end());

  std::vector<int> width(n, 1);
  for (int u : order) {
    width[u] = 1;
    if (leftChild[u] != -1) {
      width[u] += width[leftChild[u]];
    }
    if (rightChild[u] != -1) {
      width[u] += width[rightChild[u]];
    }
  }

  std::vector<std::vector<long long>> dp(n);
  for (int u : order) {
    std::vector<long long> merged(1, 1);
    int children[2] = {leftChild[u], rightChild[u]};
    for (int index = 0; index < 2; ++index) {
      int child = children[index];
      if (child == -1) {
        continue;
      }
      const std::vector<long long>& other = dp[child];
      int maxDegree = std::min(k, static_cast<int>(merged.size() + other.size()) - 2);
      std::vector<long long> next(maxDegree + 1, 0);
      for (int i = 0; i < static_cast<int>(merged.size()); ++i) {
        if (merged[i] == 0) {
          continue;
        }
        int upto = std::min(static_cast<int>(other.size()) - 1, k - i);
        for (int j = 0; j <= upto; ++j) {
          next[i + j] = (next[i + j] + merged[i] * other[j]) % MOD;
        }
      }
      merged.swap(next);
    }

    int extra = height[u] - (parent[u] == -1 ? 0 : height[parent[u]]);
    int w = width[u];
    int cappedExtra = std::min(extra, k);
    std::vector<long long> waysExtra(cappedExtra + 1, 1);
    long long falling = 1;
    for (int t = 1; t <= cappedExtra; ++t) {
      falling = falling * ((extra - t + 1) % MOD) % MOD;
      waysExtra[t] = falling * invFact[t] % MOD;
    }

    int maxDegree = std::min(k, w);
    std::vector<long long> current(maxDegree + 1, 0);
    for (int j = 0; j < static_cast<int>(merged.size()); ++j) {
      if (merged[j] == 0) {
        continue;
      }
      int maxT = std::min(std::min(extra, w - j), k - j);
      for (int t = 0; t <= maxT; ++t) {
        long long ways = merged[j] * chooseSmall(w - j, t) % MOD;
        ways = ways * waysExtra[t] % MOD * fact[t] % MOD;
        current[j + t] = (current[j + t] + ways) % MOD;
      }
    }
    dp[u].swap(current);
  }

  int rootWidth = width[root];
  std::printf("%lld\n", k <= rootWidth ? dp[root][k] : 0LL);
  return 0;
}
