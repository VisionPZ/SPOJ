#include <cstdio>

static const char *const morseTable[26] = {
".-","-...","-.-.","-..",".","..-.","--.","....","..",".---","-.-",".-..",
"--","-.","---",".--.","--.-",".-.","...","-","..-","...-",".--","-..-",
"-.--","--.."
};

static void buildAlphabet(const char *rawKey, char *cipherAlpha) {
  bool used[26] = {};
  int writePos = 0;
  for (int i = 0; rawKey[i]; ++i) {
    int letter = rawKey[i] - 'A';
    if (!used[letter]) {
      used[letter] = true;
      cipherAlpha[writePos++] = rawKey[i];
    }
  }
  for (int letter = 0; letter < 26; ++letter)
    if (!used[letter]) cipherAlpha[writePos++] = char('A' + letter);
}

static void encodeMessage(const char *rawKey, const char *plaintext, char *outLine) {
  char cipherAlpha[26];
  buildAlphabet(rawKey, cipherAlpha);
  int trigraph = 0, symCount = 0, outPos = 0;
  for (int i = 0; plaintext[i]; ++i) {
    const char *code = morseTable[plaintext[i] - 'A'];
    for (int j = 0; ; ++j) {
      int digit = code[j] == '.' ? 0 : (code[j] == '-' ? 1 : 2);
      trigraph = trigraph * 3 + digit;
      if (++symCount == 3) {
        outLine[outPos++] = cipherAlpha[trigraph];
        trigraph = symCount = 0;
      }
      if (!code[j]) break;
    }
  }
  outLine[outPos] = '\0';
}

int main() {
  static char inBuf[1 << 16], outBuf[1 << 16];
  std::setvbuf(stdin, inBuf, _IOFBF, sizeof(inBuf));
  std::setvbuf(stdout, outBuf, _IOFBF, sizeof(outBuf));
  char rawKey[128], plaintext[256], outLine[512];
  while (std::scanf("%127s%255s", rawKey, plaintext) == 2) {
    encodeMessage(rawKey, plaintext, outLine);
    std::puts(outLine);
  }
  return 0;
}
