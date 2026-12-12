#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

int main() {
  int wordCount = 0;
  if (std::scanf("%d", &wordCount) != 1) return 0;
  std::vector<std::string> words;
  words.reserve(static_cast<size_t>(wordCount));
  char buffer[32];
  for (int index = 0; index < wordCount; index++) {
    if (std::scanf("%31s", buffer) != 1) return 0;
    words.emplace_back(buffer);
  }
  std::sort(words.begin(), words.end());
  words.erase(std::unique(words.begin(), words.end()), words.end());
  int queryCount = 0;
  if (std::scanf("%d", &queryCount) != 1) return 0;
  std::string output;
  output.reserve(1u << 20);
  for (int query = 1; query <= queryCount; query++) {
    if (std::scanf("%31s", buffer) != 1) return 0;
    const std::string prefix(buffer);
    output += "Case #";
    output += std::to_string(query);
    output += ":\n";
    bool matched = false;
    std::vector<std::string>::const_iterator it =
        std::lower_bound(words.begin(), words.end(), prefix);
    while (it != words.end() && it->compare(0, prefix.size(), prefix) == 0) {
      if (it->size() > prefix.size()) {
        output += *it;
        output += '\n';
        matched = true;
      }
      ++it;
    }
    if (!matched) output += "No match.\n";
    if (output.size() >= (1u << 22)) {
      std::fwrite(output.data(), 1, output.size(), stdout);
      output.clear();
    }
  }
  std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}
