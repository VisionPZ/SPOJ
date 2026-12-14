#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

std::vector<int> prefixFunction(const std::string &text) {
  std::vector<int> pi(text.size());
  for (int index = 1; index < static_cast<int>(text.size()); index++) {
    int fallback = pi[index - 1];
    while (fallback > 0 && text[index] != text[fallback]) {
      fallback = pi[fallback - 1];
    }
    if (text[index] == text[fallback]) {
      fallback++;
    }
    pi[index] = fallback;
  }
  return pi;
}

bool contains(const std::string &haystack, const std::string &needle) {
  if (needle.empty()) {
    return true;
  }
  if (needle.size() > haystack.size()) {
    return false;
  }
  std::vector<int> pi = prefixFunction(needle);
  int matched = 0;
  for (int index = 0; index < static_cast<int>(haystack.size()); index++) {
    while (matched > 0 && haystack[index] != needle[matched]) {
      matched = pi[matched - 1];
    }
    if (haystack[index] == needle[matched]) {
      matched++;
    }
    if (matched == static_cast<int>(needle.size())) {
      return true;
    }
  }
  return false;
}

int overlap(const std::string &left, const std::string &right) {
  std::string joined = right;
  joined.push_back('#');
  joined += left;
  std::vector<int> pi = prefixFunction(joined);
  return pi.back();
}

int main() {
  static char buffer[100005];
  while (std::scanf("%100000s", buffer) == 1) {
    std::string strings[3];
    strings[0] = buffer;
    bool complete = true;
    for (int index = 1; index < 3; index++) {
      if (std::scanf("%100000s", buffer) != 1) {
        complete = false;
        break;
      }
      strings[index] = buffer;
    }
    if (!complete) {
      break;
    }
    std::vector<std::string> kept;
    for (int index = 0; index < 3; index++) {
      bool inside = false;
      for (int other = 0; other < 3; other++) {
        if (index == other) {
          continue;
        }
        if (contains(strings[other], strings[index])) {
          if (strings[other].size() == strings[index].size() && other > index) {
            continue;
          }
          inside = true;
          break;
        }
      }
      if (!inside) {
        kept.push_back(strings[index]);
      }
    }
    std::vector<int> order(kept.size());
    for (int index = 0; index < static_cast<int>(order.size()); index++) {
      order[index] = index;
    }
    int best = -1;
    do {
      int length = static_cast<int>(kept[order[0]].size());
      for (int position = 1; position < static_cast<int>(order.size()); position++) {
        length += static_cast<int>(kept[order[position]].size()) -
                  overlap(kept[order[position - 1]], kept[order[position]]);
      }
      if (best < 0 || length < best) {
        best = length;
      }
    } while (std::next_permutation(order.begin(), order.end()));
    std::printf("%d\n", best);
  }
  return 0;
}
