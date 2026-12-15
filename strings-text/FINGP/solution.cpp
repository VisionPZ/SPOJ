#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

int main() {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  std::string pattern;
  if (!std::getline(std::cin, pattern)) return 0;
  if (!pattern.empty() && pattern.back() == '\r') pattern.pop_back();
  std::string countLine;
  if (!std::getline(std::cin, countLine)) return 0;
  int fingerprintCount = 0;
  for (char character : countLine) {
    if (character >= '0' && character <= '9') {
      fingerprintCount = fingerprintCount * 10 + (character - '0');
    }
  }
  std::vector<std::string> matches;
  for (int index = 0; index < fingerprintCount; index++) {
    std::string fingerprint;
    if (!std::getline(std::cin, fingerprint)) break;
    if (!fingerprint.empty() && fingerprint.back() == '\r') fingerprint.pop_back();
    if (fingerprint.size() >= pattern.size() &&
        fingerprint.compare(fingerprint.size() - pattern.size(), pattern.size(), pattern) == 0) {
      matches.push_back(fingerprint);
    }
  }
  std::sort(matches.begin(), matches.end());
  if (matches.empty()) {
    std::cout << "Wrong fingerprints!\n";
  } else {
    std::cout << matches.size() << "\n";
    for (const std::string& match : matches) std::cout << match << "\n";
  }
  return 0;
}
