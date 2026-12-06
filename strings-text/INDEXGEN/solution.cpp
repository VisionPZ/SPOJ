#include <cstdio>
#include <cstring>
#include <cctype>
#include <algorithm>

struct PageRef {
  int pages[10];
  int count;
};

struct SecondaryEntry {
  char name[80];
  PageRef refs;
};

struct PrimaryEntry {
  char name[80];
  PageRef refs;
  SecondaryEntry secondaries[5];
  int secondaryCount;
};

struct Document {
  PrimaryEntry primaries[20];
  int primaryCount;
};

static char inputBuf[2000000];
static int inputLen;
static int readPos;

static char outputBuf[2000000];
static int outPos;

static Document docs[500];
static int docCount;
static int currentPage;

static void flushOut() {
  fwrite(outputBuf, 1, outPos, stdout);
  outPos = 0;
}

static void writeStr(const char* s) {
  int len = strlen(s);
  if (outPos + len > 1800000) flushOut();
  memcpy(outputBuf + outPos, s, len);
  outPos += len;
}

static void writeInt(int v) {
  char buf[12];
  int len = 0;
  if (v == 0) buf[len++] = '0';
  else {
    while (v > 0) { buf[len++] = '0' + (v % 10); v /= 10; }
    for (int i = 0; i < len / 2; ++i) { char t = buf[i]; buf[i] = buf[len-1-i]; buf[len-1-i] = t; }
  }
  if (outPos + len + 10 > 1800000) flushOut();
  memcpy(outputBuf + outPos, buf, len);
  outPos += len;
}

static PrimaryEntry* findPrimary(Document* doc, const char* name) {
  for (int i = 0; i < doc->primaryCount; ++i)
    if (strcasecmp(doc->primaries[i].name, name) == 0) return &doc->primaries[i];
  return NULL;
}

static SecondaryEntry* findSecondary(PrimaryEntry* p, const char* name) {
  for (int i = 0; i < p->secondaryCount; ++i)
    if (strcasecmp(p->secondaries[i].name, name) == 0) return &p->secondaries[i];
  return NULL;
}

static void addPage(PageRef* r, int page) {
  int i = 0;
  while (i < r->count && r->pages[i] < page) ++i;
  if (i < r->count && r->pages[i] == page) return;
  for (int j = r->count; j > i; --j) r->pages[j] = r->pages[j-1];
  r->pages[i] = page;
  ++r->count;
}

static int cmpPrimary(const void* a, const void* b) {
  return strcasecmp(((const PrimaryEntry*)a)->name, ((const PrimaryEntry*)b)->name);
}

static int cmpSecondary(const void* a, const void* b) {
  return strcasecmp(((const SecondaryEntry*)a)->name, ((const SecondaryEntry*)b)->name);
}

static void normalizeAndSplit(char* buf, int blen, const char** primaryOut, const char** secondaryOut) {
  static char primBuf[80], secBuf[80];
  primBuf[0] = '\0';
  secBuf[0] = '\0';
  *primaryOut = NULL;
  *secondaryOut = NULL;

  int pct = -1, dll = -1;
  for (int i = 0; i < blen; ++i) {
    if (buf[i] == '%' && pct < 0) pct = i;
    if (buf[i] == '$' && dll < 0) dll = i;
  }

  int textStart = 0, textEnd = blen - 1;
  int primStart, primEnd;
  int secStart, secEnd;

  while (textStart < blen && buf[textStart] == ' ') ++textStart;
  while (textEnd >= textStart && buf[textEnd] == ' ') --textEnd;

  if (pct >= 0 && dll >= 0 && dll > pct) {
    primStart = pct + 1;
    while (primStart < blen && buf[primStart] == ' ') ++primStart;
    primEnd = dll - 1;
    while (primEnd >= primStart && buf[primEnd] == ' ') --primEnd;

    secStart = dll + 1;
    while (secStart < blen && buf[secStart] == ' ') ++secStart;
    secEnd = blen - 1;
    while (secEnd >= secStart && buf[secEnd] == ' ') --secEnd;

    int plen = 0;
    for (int i = primStart; i <= primEnd; ++i) primBuf[plen++] = buf[i];
    primBuf[plen] = '\0';
    *primaryOut = primBuf;

    int slen = 0;
    for (int i = secStart; i <= secEnd; ++i) secBuf[slen++] = buf[i];
    secBuf[slen] = '\0';
    *secondaryOut = secBuf;
  } else if (pct >= 0) {
    primStart = pct + 1;
    while (primStart < blen && buf[primStart] == ' ') ++primStart;
    primEnd = blen - 1;
    while (primEnd >= primStart && buf[primEnd] == ' ') --primEnd;

    if (dll >= 0) {
      secStart = dll + 1;
      while (secStart < blen && buf[secStart] == ' ') ++secStart;
      secEnd = blen - 1;
      while (secEnd >= secStart && buf[secEnd] == ' ') --secEnd;

      int slen = 0;
      for (int i = secStart; i <= secEnd; ++i) secBuf[slen++] = buf[i];
      secBuf[slen] = '\0';
      *secondaryOut = secBuf;
    }

    int plen = 0;
    for (int i = primStart; i <= primEnd; ++i) primBuf[plen++] = buf[i];
    primBuf[plen] = '\0';
    *primaryOut = primBuf;
  } else if (dll >= 0) {
    textEnd = dll - 1;
    while (textEnd >= textStart && buf[textEnd] == ' ') --textEnd;

    secStart = dll + 1;
    while (secStart < blen && buf[secStart] == ' ') ++secStart;
    secEnd = blen - 1;
    while (secEnd >= secStart && buf[secEnd] == ' ') --secEnd;

    int plen = 0;
    for (int i = textStart; i <= textEnd; ++i) primBuf[plen++] = buf[i];
    primBuf[plen] = '\0';
    *primaryOut = primBuf;

    int slen = 0;
    for (int i = secStart; i <= secEnd; ++i) secBuf[slen++] = buf[i];
    secBuf[slen] = '\0';
    *secondaryOut = secBuf;
  } else {
    int plen = 0;
    for (int i = textStart; i <= textEnd; ++i) primBuf[plen++] = buf[i];
    primBuf[plen] = '\0';
    *primaryOut = primBuf;
  }
}

static void processMarker(Document* doc, const char* rawText, int rawLen) {
  char buf[80];
  int blen = 0;
  for (int i = 0; i < rawLen && blen < 79; ++i) {
    if (rawText[i] == '\n' || rawText[i] == '\r') {
      if (blen > 0 && buf[blen-1] != ' ') buf[blen++] = ' ';
    } else if (rawText[i] == ' ' || rawText[i] == '\t') {
      if (blen > 0 && buf[blen-1] != ' ') buf[blen++] = ' ';
    } else {
      buf[blen++] = rawText[i];
    }
  }
  buf[blen] = '\0';
  if (blen == 0) return;

  const char* primaryStr;
  const char* secondaryStr;
  normalizeAndSplit(buf, blen, &primaryStr, &secondaryStr);

  if (primaryStr == NULL || primaryStr[0] == '\0') return;

  PrimaryEntry* pe = findPrimary(doc, primaryStr);
  if (pe == NULL) {
    pe = &doc->primaries[doc->primaryCount++];
    strcpy(pe->name, primaryStr);
    pe->refs.count = 0;
    pe->secondaryCount = 0;
  }

  if (secondaryStr != NULL && strlen(secondaryStr) > 0) {
    SecondaryEntry* se = findSecondary(pe, secondaryStr);
    if (se == NULL) {
      se = &pe->secondaries[pe->secondaryCount++];
      strcpy(se->name, secondaryStr);
      se->refs.count = 0;
    }
    addPage(&se->refs, currentPage);
  } else {
    addPage(&pe->refs, currentPage);
  }
}

static void readAll() {
  inputLen = 0;
  int n;
  while ((n = fread(inputBuf + inputLen, 1, sizeof(inputBuf) - inputLen, stdin)) > 0) {
    inputLen += n;
    if (inputLen >= (int)sizeof(inputBuf)) break;
  }
}

int main() {
  readAll();
  readPos = 0;
  docCount = 0;

  while (readPos < inputLen) {
    Document* doc = &docs[docCount];
    doc->primaryCount = 0;
    currentPage = 1;

    while (readPos < inputLen) {
      char c = inputBuf[readPos];
      if (c == '*') {
        if (readPos + 1 < inputLen && inputBuf[readPos + 1] == '*') {
          readPos += 2;
          goto endAll;
        }
        int nlPos = readPos + 1;
        while (nlPos < inputLen && (inputBuf[nlPos] == ' ' || inputBuf[nlPos] == '\t')) ++nlPos;
        if (nlPos < inputLen && inputBuf[nlPos] == '\n') {
          readPos = nlPos + 1;
          break;
        }
        ++readPos;
      } else if (c == '{') {
        ++readPos;
        char marker[80];
        int mlen = 0;
        while (readPos < inputLen && inputBuf[readPos] != '}' && mlen < 79) {
          if (inputBuf[readPos] == '\n') {
            if (mlen > 0) marker[mlen++] = ' ';
          } else {
            marker[mlen++] = inputBuf[readPos];
          }
          ++readPos;
        }
        if (readPos < inputLen && inputBuf[readPos] == '}') ++readPos;
        processMarker(doc, marker, mlen);
      } else if (c == '&') {
        ++currentPage;
        ++readPos;
      } else {
        ++readPos;
      }
    }

    qsort(doc->primaries, doc->primaryCount, sizeof(PrimaryEntry), cmpPrimary);
    for (int i = 0; i < doc->primaryCount; ++i)
      qsort(doc->primaries[i].secondaries, doc->primaries[i].secondaryCount, sizeof(SecondaryEntry), cmpSecondary);
    ++docCount;
  }

endAll:

  for (int d = 0; d < docCount; ++d) {
    char hdr[32];
    int hlen = snprintf(hdr, sizeof(hdr), "DOCUMENT %d\n", d + 1);
    if (outPos + hlen > 1800000) flushOut();
    memcpy(outputBuf + outPos, hdr, hlen);
    outPos += hlen;

    Document* doc = &docs[d];
    for (int p = 0; p < doc->primaryCount; ++p) {
      PrimaryEntry* pr = &doc->primaries[p];
      writeStr(pr->name);
      if (pr->refs.count > 0) {
        writeStr(", ");
        for (int r = 0; r < pr->refs.count; ++r) {
          if (r > 0) writeStr(", ");
          writeInt(pr->refs.pages[r]);
        }
      }
      writeStr("\n");

      for (int s = 0; s < pr->secondaryCount; ++s) {
        SecondaryEntry* se = &pr->secondaries[s];
        writeStr("+ ");
        writeStr(se->name);
        writeStr(", ");
        for (int r = 0; r < se->refs.count; ++r) {
          if (r > 0) writeStr(", ");
          writeInt(se->refs.pages[r]);
        }
        writeStr("\n");
      }
    }
  }

  flushOut();
  return 0;
}