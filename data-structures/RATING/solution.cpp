#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

constexpr int ratingLimit = 100000;

int fenwick[ratingLimit + 2];

void addRating(int rating) {
  for (int position = rating; position <= ratingLimit; position += position & -position) {
    fenwick[position]++;
  }
}

int countUpTo(int rating) {
  int total = 0;
  for (int position = rating; position > 0; position -= position & -position) {
    total += fenwick[position];
  }
  return total;
}

struct Coder {
  int openRating;
  int highRating;
  int originalIndex;
};

int main() {
  int coderCount;
  if (std::scanf("%d", &coderCount) != 1) return 0;
  std::vector<Coder> coders(coderCount);
  for (int index = 0; index < coderCount; index++) {
    coders[index].originalIndex = index;
    if (std::scanf("%d %d", &coders[index].openRating, &coders[index].highRating) != 2) {
      return 0;
    }
  }
  std::sort(coders.begin(), coders.end(), [](const Coder &left, const Coder &right) {
    if (left.openRating != right.openRating) return left.openRating < right.openRating;
    return left.highRating < right.highRating;
  });
  std::vector<int> answers(coderCount);
  int groupStart = 0;
  while (groupStart < coderCount) {
    int groupEnd = groupStart;
    while (groupEnd < coderCount &&
           coders[groupEnd].openRating == coders[groupStart].openRating) {
      groupEnd++;
    }
    int runStart = groupStart;
    for (int position = groupStart; position < groupEnd; position++) {
      if (position > groupStart &&
          coders[position].highRating != coders[position - 1].highRating) {
        runStart = position;
      }
      answers[coders[position].originalIndex] =
          countUpTo(coders[position].highRating) + (runStart - groupStart);
    }
    for (int position = groupStart; position < groupEnd; position++) {
      addRating(coders[position].highRating);
    }
    groupStart = groupEnd;
  }
  std::string output;
  output.reserve(static_cast<size_t>(coderCount) * 7);
  for (int index = 0; index < coderCount; index++) {
    output += std::to_string(answers[index]);
    output += '\n';
  }
  std::fwrite(output.data(), 1, output.size(), stdout);
  return 0;
}
