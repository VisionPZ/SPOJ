import random
import os
import re
import sys


def parse_marker(marker):
    content = marker[1:-1]
    content = re.sub(r'\s*\n\s*', ' ', content)
    text = content
    primary = text
    secondary = None
    pct_idx = text.find('%')
    if pct_idx >= 0:
        secondary_idx = text.find('$', pct_idx + 1)
        if secondary_idx >= 0:
            secondary = text[secondary_idx+1:]
            primary = text[pct_idx+1:secondary_idx]
        else:
            primary = text[pct_idx+1:]
        text = text[:pct_idx]
        primary = primary.strip()
        if secondary is not None:
            secondary = secondary.strip()
    else:
        dll_idx = text.find('$')
        if dll_idx >= 0:
            secondary = text[dll_idx+1:].strip()
            text = text[:dll_idx]
            primary = text
    text = text.strip()
    primary = primary.strip()
    if primary == '':
        primary = text
    if secondary is not None and secondary == '':
        secondary = None
    if primary == '':
        return ('', '', None)
    return (text, primary, secondary)


def process_document(text):
    entries = {}
    page = 1
    pos = 0
    while pos < len(text):
        if text[pos] == '{':
            start = pos
            depth = 1
            pos += 1
            while pos < len(text) and depth > 0:
                if text[pos] == '{':
                    depth += 1
                elif text[pos] == '}':
                    depth -= 1
                pos += 1
            marker = text[start:pos]
            _, primary, secondary = parse_marker(marker)
            if not primary:
                continue
            pkey = primary.lower()
            if pkey not in entries:
                entries[pkey] = {'orig': primary, 'refs': set(), 'secondary': {}}
            entry = entries[pkey]
            if secondary:
                skey = secondary.lower()
                if skey not in entry['secondary']:
                    entry['secondary'][skey] = {'orig': secondary, 'refs': set()}
                entry['secondary'][skey]['refs'].add(page)
            else:
                entry['refs'].add(page)
        elif text[pos] == '&':
            page += 1
            pos += 1
        else:
            pos += 1
    return entries


def produce_output(doc_num, entries):
    lines = [f'DOCUMENT {doc_num}']
    sorted_keys = sorted(entries.keys())
    for pkey in sorted_keys:
        entry = entries[pkey]
        primary = entry['orig']
        refs = sorted(entry['refs'])
        if refs:
            lines.append(f'{primary}, {", ".join(str(r) for r in refs)}')
        else:
            lines.append(primary)
        sorted_sec_keys = sorted(entry['secondary'].keys())
        for skey in sorted_sec_keys:
            sec = entry['secondary'][skey]
            sec_refs = sorted(sec['refs'])
            lines.append(f'+ {sec["orig"]}, {", ".join(str(r) for r in sec_refs)}')
    return '\n'.join(lines) + '\n'


def build_all_documents(data):
    docs_data = []
    current_doc = []
    in_doc = False
    pos = 0
    while pos < len(data):
        if data[pos:].startswith('**\n') or data[pos:] == '**':
            if in_doc and current_doc:
                docs_data.append(''.join(current_doc))
            break
        if data[pos:].startswith('*\n'):
            if in_doc:
                docs_data.append(''.join(current_doc))
                current_doc = []
                in_doc = False
            pos += 2
            continue
        if not in_doc:
            in_doc = True
        current_doc.append(data[pos])
        pos += 1
    if current_doc:
        docs_data.append(''.join(current_doc))
    return docs_data


def expected(data):
    docs = [d.strip() for d in build_all_documents(data)]
    output_parts = []
    for i, doc in enumerate(docs, 1):
        entries = process_document(doc)
        output_parts.append(produce_output(i, entries))
    return ''.join(output_parts)


def sample_input():
    return 'Call me Ishmael.\n*\nOne {fish $unary}, two {fish$ binary},&red {fish $ scarlet}, blue {fish$\nazure}. & By { Dr. Seuss }.\n*\nThis is a {simple } & & { document} that &{\nsimply %simple\n$adverb\n} & {illustrates %vision} &&&&& one {simple-minded% simple} {Judge}\'s {vision} \nfor what a {document } might { look % vision} like.\n*\n**'


def edge_identical_text_different_form():
    return 'First {Hello World} & {hello world}. Second {HELLO WORLD}.\n*\n'


def edge_prime_free():
    return 'Doc with no markers at all.\n*\n'


def edge_page_boundary():
    return 'First {term} & second {term} & third {term}.\n*\n'


def edge_multi_line_marker():
    return '{simple %test\n$secondary}.\n*\n'


def edge_empty_entry():
    return 'Marked {   } nothing.\n*\n'


def edge_secondary_no_primary_ref():
    return '{text$secondary} {text} {text$other}.\n*\n'


def edge_case_insensitive():
    return '{Apple} {apple} {APPLE}.\n*\n'


def edge_just_percent():
    return '{text%primary} something.\n*\n'


def edge_just_dollar():
    return '{text$secondary} something.\n*\n'


def edges():
    cases = [
        edge_identical_text_different_form(),
        edge_prime_free(),
        edge_page_boundary(),
        edge_multi_line_marker(),
        edge_empty_entry(),
        edge_secondary_no_primary_ref(),
        edge_case_insensitive(),
        edge_just_percent(),
        edge_just_dollar(),
    ]
    return ''.join(cases) + '**'


def random_case(rng):
    lines = []
    pages = rng.randint(1, 5)
    markers_per_page = rng.randint(0, 5)
    for _ in range(pages):
        for _ in range(markers_per_page):
            has_percent = rng.random() < 0.3
            has_dollar = rng.random() < 0.5
            text_len = rng.randint(1, 10)
            text = rng.choice(['term', 'word', 'phrase', 'entry', 'item', 'test', 'alpha', 'beta', 'gamma', 'delta', 'apple', 'banana', 'cherry'])
            if has_percent and has_dollar:
                prim = rng.choice(['main', 'primary', 'head', 'lead', 'chief', 'key', 'core', 'prime'])
                sec = rng.choice(['sub', 'secondary', 'minor', 'side', 'extra', 'detail'])
                lines.append(f'{{{text}%{prim}${sec}}} ')
            elif has_percent:
                prim = rng.choice(['main', 'primary', 'head', 'lead', 'chief', 'key', 'core', 'prime'])
                lines.append(f'{{{text}%{prim}}} ')
            elif has_dollar:
                sec = rng.choice(['sub', 'secondary', 'minor', 'side', 'extra', 'detail'])
                lines.append(f'{{{text}${sec}}} ')
            else:
                lines.append(f'{{{text}}} ')
            if rng.random() < 0.3:
                lines.append('& ')
        if rng.random() < 0.4:
            lines.append('\n')
    text = (''.join(lines)).strip()
    if not text:
        text = '{default}'
    return text + '\n*\n'


def random_cases(count, seed):
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        case = random_case(rng)
        cases.append(case)
    return ''.join(cases)


def io_max():
    rng = random.Random(42)
    parts = []
    for doc_idx in range(5):
        parts.append(f'Doc {doc_idx} ')
        for _ in range(100):
            has_dollar = rng.random() < 0.5
            text = rng.choice(['alpha', 'beta', 'gamma', 'delta', 'zeta', 'eta', 'theta', 'iota', 'kappa', 'lambda'])
            if has_dollar:
                sec = rng.choice(['sub1', 'sub2'])
                parts.append(f'{{{text}${sec}}} ')
            else:
                parts.append(f'{{{text}}} ')
            if rng.random() < 0.15:
                parts.append('& ')
        parts.append('\n*\n')
    return ''.join(parts) + '**'


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'write'
    if mode == 'expected':
        sys.stdout.write(expected(sys.stdin.read()))
    elif mode == 'write':
        os.makedirs('in', exist_ok=True)
        os.makedirs('out', exist_ok=True)
        samples = {
            '1_sample': sample_input(),
            '2_edges': edges(),
            '3_random': random_cases(20, 7),
            '4_io': io_max(),
        }
        for name, data in samples.items():
            open(f'in/{name}.txt', 'w').write(data)
            open(f'out/{name}.out', 'w').write(expected(data))
        print('cases written')
    else:
        raise SystemExit('unknown mode')