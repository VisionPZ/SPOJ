#include <cstdio>
#include <string>
#include <vector>

int main() {
  std::vector<int> lengths;
  int maximumLength = 0;
  int length;
  while (std::scanf("%d", &length) == 1 && length != 0) {
    lengths.push_back(length);
    if (length > maximumLength) maximumLength = length;
  }
  std::string word = "0";
  while (static_cast<int>(word.size()) < maximumLength) {
    std::string expanded;
    expanded.reserve(word.size() * 3);
    for (char symbol : word) {
      if (symbol == '0') expanded += "012";
      else if (symbol == '1') expanded += "02";
      else expanded += '1';
    }
    word.swap(expanded);
  }
  std::string output;
  for (int wanted : lengths) {
    for (int index = 0; index < wanted; index++) {
      output += word[index] == '0' ? 'N' : word[index] == '1' ? 'O' : 'P';
    }
    output += '\n';
  }
  std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}
