#include <cstdio>
#include <string>

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  std::string output;
  output.reserve(1 << 22);
  while (caseCount-- > 0) {
    static char source[1 << 20];
    if (std::scanf("%1048575s", source) != 1) return 0;
    const std::size_t cap = 1000000;
    std::string expanded;
    for (const char *cursor = source; *cursor != '\0'; ++cursor) {
      const char current = *cursor;
      if (current >= 'a' && current <= 'z') {
        if (expanded.size() < cap) expanded.push_back(current);
        continue;
      }
      const int times = current - '0';
      if (times == 0) {
        expanded.clear();
      } else if (times >= 2 && expanded.size() < cap) {
        const std::string base = expanded;
        for (int round = 1; round < times && expanded.size() < cap; ++round) {
          const std::size_t room = cap - expanded.size();
          expanded.append(base, 0, room < base.size() ? room : base.size());
        }
      }
    }
    int queryCount;
    if (std::scanf("%d", &queryCount) != 1) return 0;
    for (int index = 0; index < queryCount; ++index) {
      long long position;
      if (std::scanf("%lld", &position) != 1) return 0;
      if (position >= 1 &&
          position <= static_cast<long long>(expanded.size())) {
        output.push_back(expanded[static_cast<std::size_t>(position - 1)]);
        output.push_back('\n');
      } else {
        output += "-1\n";
      }
    }
  }
  std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}
