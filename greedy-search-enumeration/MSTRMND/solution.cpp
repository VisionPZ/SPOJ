#include <cstdio>
#include <vector>

struct Code {
  int digit[4];
};

static int exactCount(const Code &guess, const Code &candidate) {
  int exact = 0;
  for (int i = 0; i < 4; i++) {
    if (guess.digit[i] == candidate.digit[i]) exact++;
  }
  return exact;
}

static int whiteCount(const Code &guess, const Code &candidate) {
  int shared = 0;
  for (int color = 1; color <= 6; color++) {
    int inGuess = 0;
    int inCandidate = 0;
    for (int i = 0; i < 4; i++) {
      if (guess.digit[i] == color) inGuess++;
      if (candidate.digit[i] == color) inCandidate++;
    }
    shared += inGuess < inCandidate ? inGuess : inCandidate;
  }
  return shared - exactCount(guess, candidate);
}

static bool matchesCounts(const Code &guess, const int feedback[4],
                          const Code &candidate) {
  int exactFeedback = 0;
  int whiteFeedback = 0;
  for (int i = 0; i < 4; i++) {
    if (feedback[i] == 1) {
      exactFeedback++;
      if (candidate.digit[i] != guess.digit[i]) return false;
    } else if (feedback[i] == 0) {
      whiteFeedback++;
    }
  }
  if (exactCount(guess, candidate) != exactFeedback) return false;
  return whiteCount(guess, candidate) == whiteFeedback;
}

static bool matchesExact(const Code &guess, const int feedback[4],
                         const Code &candidate) {
  for (int i = 0; i < 4; i++) {
    if (feedback[i] == 1 && candidate.digit[i] != guess.digit[i]) return false;
  }
  return true;
}

static bool sameCode(const Code &first, const Code &second) {
  for (int i = 0; i < 4; i++) {
    if (first.digit[i] != second.digit[i]) return false;
  }
  return true;
}

int main() {
  std::vector<Code> allCodes;
  for (int a = 1; a <= 6; a++) {
    for (int b = 1; b <= 6; b++) {
      for (int c = 1; c <= 6; c++) {
        for (int d = 1; d <= 6; d++) {
          Code code;
          code.digit[0] = a;
          code.digit[1] = b;
          code.digit[2] = c;
          code.digit[3] = d;
          allCodes.push_back(code);
        }
      }
    }
  }
  std::vector<Code> candidates = allCodes;
  for (int turn = 0; turn < 10; turn++) {
    if (candidates.empty()) break;
    const Code guess = candidates.front();
    printf("%d %d %d %d\n", guess.digit[0], guess.digit[1], guess.digit[2],
           guess.digit[3]);
    fflush(stdout);
    int feedback[4];
    bool complete = true;
    for (int i = 0; i < 4; i++) {
      if (scanf("%d", &feedback[i]) != 1) {
        complete = false;
        break;
      }
    }
    if (!complete) break;
    if (feedback[0] == 1 && feedback[1] == 1 && feedback[2] == 1 &&
        feedback[3] == 1) {
      break;
    }
    std::vector<Code> remaining;
    remaining.reserve(candidates.size());
    for (const Code &candidate : candidates) {
      if (matchesCounts(guess, feedback, candidate)) remaining.push_back(candidate);
    }
    if (remaining.empty()) {
      for (const Code &candidate : candidates) {
        if (matchesExact(guess, feedback, candidate)) remaining.push_back(candidate);
      }
    }
    if (remaining.empty()) {
      for (const Code &candidate : allCodes) {
        if (!sameCode(candidate, guess)) remaining.push_back(candidate);
      }
    }
    candidates.swap(remaining);
  }
  return 0;
}