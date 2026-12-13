#include <cstdio>
#include <cstring>
#include <utility>
#include <vector>

namespace {

class SuffixAutomaton {
 public:
  explicit SuffixAutomaton(int capacity) {
    link_.reserve(2 * capacity + 2);
    length_.reserve(2 * capacity + 2);
    edges_.reserve(2 * capacity + 2);
    link_.push_back(-1);
    length_.push_back(0);
    edges_.emplace_back();
  }

  int Extend(int last, unsigned char symbol) {
    int current = NewState(length_[last] + 1);
    int state = last;
    while (state != -1 && FindEdge(state, symbol) == -1) {
      edges_[state].emplace_back(symbol, current);
      state = link_[state];
    }
    if (state == -1) {
      link_[current] = 0;
    } else {
      int next = FindEdge(state, symbol);
      if (length_[state] + 1 == length_[next]) {
        link_[current] = next;
      } else {
        int clone = NewState(length_[state] + 1);
        edges_[clone] = edges_[next];
        link_[clone] = link_[next];
        while (state != -1 && FindEdge(state, symbol) == next) {
          for (auto& edge : edges_[state]) {
            if (edge.first == symbol) {
              edge.second = clone;
              break;
            }
          }
          state = link_[state];
        }
        link_[next] = clone;
        link_[current] = clone;
      }
    }
    return current;
  }

  bool Contains(const char* text, int size) const {
    int state = 0;
    for (int index = 0; index < size; index++) {
      state = FindEdge(state, static_cast<unsigned char>(text[index]));
      if (state == -1) return false;
    }
    return true;
  }

 private:
  int NewState(int len) {
    link_.push_back(-1);
    length_.push_back(len);
    edges_.emplace_back();
    return static_cast<int>(link_.size()) - 1;
  }

  int FindEdge(int state, unsigned char symbol) const {
    for (const auto& edge : edges_[state]) {
      if (edge.first == symbol) return edge.second;
    }
    return -1;
  }

  std::vector<int> link_;
  std::vector<int> length_;
  std::vector<std::vector<std::pair<unsigned char, int>>> edges_;
};

}

int main() {
  constexpr int kMaxTextLength = 100000;
  constexpr int kMaxPatternLength = 2000;
  std::vector<char> text(kMaxTextLength + 1);
  std::vector<char> pattern(kMaxPatternLength + 1);
  while (std::scanf("%100000s", text.data()) == 1) {
    int queryCount = 0;
    if (std::scanf("%d", &queryCount) != 1) break;
    const int textLength = static_cast<int>(std::strlen(text.data()));
    SuffixAutomaton automaton(textLength);
    int last = 0;
    for (int index = 0; index < textLength; index++) {
      last = automaton.Extend(last, static_cast<unsigned char>(text[index]));
    }
    for (int query = 0; query < queryCount; query++) {
      if (std::scanf("%2000s", pattern.data()) != 1) return 0;
      const bool found = automaton.Contains(
          pattern.data(), static_cast<int>(std::strlen(pattern.data())));
      std::printf("%c\n", found ? 'Y' : 'N');
    }
  }
  return 0;
}
