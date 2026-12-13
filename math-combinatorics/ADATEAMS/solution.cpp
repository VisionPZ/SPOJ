#include <cstdio>
#include <vector>

constexpr int kMod = 1000000007;

long long power(long long base, long long exponent) {
  long long result = 1;
  base %= kMod;
  while (exponent > 0) {
    if ((exponent & 1) != 0) result = result * base % kMod;
    base = base * base % kMod;
    exponent >>= 1;
  }
  return result;
}

struct Query {
  int schools;
  int chosenSchools;
  int students;
  int chosenStudents;
};

int main() {
  std::vector<Query> queries;
  Query query{};
  while (std::scanf("%d %d %d %d", &query.schools, &query.chosenSchools,
                    &query.students, &query.chosenStudents) == 4) {
    queries.push_back(query);
  }
  int limit = 0;
  for (const Query& item : queries) {
    if (item.schools > limit) limit = item.schools;
    if (item.students > limit) limit = item.students;
  }
  std::vector<long long> factorial(limit + 1);
  std::vector<long long> inverseFactorial(limit + 1);
  factorial[0] = 1;
  for (int value = 1; value <= limit; value++) {
    factorial[value] = factorial[value - 1] * value % kMod;
  }
  inverseFactorial[limit] = power(factorial[limit], kMod - 2);
  for (int value = limit; value > 0; value--) {
    inverseFactorial[value - 1] = inverseFactorial[value] * value % kMod;
  }
  auto choose = [&](int n, int k) -> long long {
    if (k < 0 || k > n) return 0;
    return factorial[n] * inverseFactorial[k] % kMod * inverseFactorial[n - k] % kMod;
  };
  for (const Query& item : queries) {
    long long perSchool = choose(item.students, item.chosenStudents);
    long long answer = choose(item.schools, item.chosenSchools) *
                       power(perSchool, item.chosenSchools) % kMod;
    std::printf("%lld\n", answer);
  }
  return 0;
}
