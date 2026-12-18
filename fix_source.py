#!/usr/bin/env python3
"""Jalankan dari folder repo:  python fix_source.py          (perbaiki + cek)
                             python fix_source.py --push   (lalu commit + push)"""
import pathlib, re, subprocess, sys

SKIP = re.compile(r'//[^\n]*|/\*.*?\*/|~/(?:\\.|[^/\\\n])+/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', re.S)
TOKEN = re.compile(r'#if\b|#elseif\b|#else\b|#end\b|[{}]')
DECL = r'(?:(?:private|extern|final)\s+)?(?:class|enum|typedef|abstract|interface)\b'


def mask(s):
    """Hapus isi komentar dan string, nomor baris tetap sama."""
    return SKIP.sub(lambda m: re.sub(r'[^\n]', ' ', m.group()), s)


def analyze(s):
    code = mask(s)
    depth, stack, problems, candidates = 0, [], [], []
    for m in TOKEN.finditer(code):
        t, line = m.group(), code.count('\n', 0, m.start()) + 1
        if t == '#if':
            stack.append({'line': line, 'start': depth, 'first': None,
                          'a': [0, 0], 'b': [0, 0], 'end_at': None})
        elif t in ('#else', '#elseif', '#end'):
            if not stack:
                problems.append((line, t + ' tanpa #if'))
                continue
            f = stack[-1]
            if f['first'] is not None and depth != f['first']:
                problems.append((f['line'], 'jumlah { } antar cabang #if ini tidak sama'))
            if t == '#end':
                if f['first'] is not None:
                    depth = f['first']
                stack.pop()
            else:
                if f['first'] is None:
                    f['first'] = depth
                depth = f['start']
        else:
            i = 0 if t == '{' else 1
            depth += 1 if t == '{' else -1
            for f in stack:
                key = 'a' if f['first'] is None else 'b'
                f[key][i] += 1
                if key == 'b' and f['end_at'] is None and f['a'][0] and f['a'] == f['b']:
                    f['end_at'] = line
            if depth < 0:
                problems.append((line, 'ada } berlebih'))
                depth = 0
            elif depth == 0 and t == '}' and not stack:
                if not re.match(r'\s*($|' + DECL + r'|import\b|using\b|@|#)', code[m.end():]):
                    problems.append((line, 'class tertutup terlalu cepat di sini'))
    for f in stack:
        problems.append((f['line'], '#if ini tidak punya #end'))
        if f['end_at']:
            candidates.append(f['end_at'])
    if depth > 0:
        problems.append((code.count('\n') + 1, f'kurang {depth} buah }}'))
    return problems, candidates


def move_imports(s):
    """Pindahkan import/using yang berada di bawah deklarasi (di luar blok #if)."""
    lines, code = s.split('\n'), mask(s).split('\n')
    first, level, late = None, 0, []
    for i, c in enumerate(code):
        if first is None and level == 0 and re.match(r'\s*(?:@.*\s)?' + DECL, c):
            first = i
        elif first is not None and level == 0 and re.match(r'\s*(import|using)\s+[\w.*]+(\s+(as|in)\s+\w+)?\s*;\s*$', c):
            late.append(i)
        level += len(re.findall(r'#if\b', c)) - len(re.findall(r'#end\b', c))
    if not late:
        return s
    moved = [lines[i] for i in late]
    for i in reversed(late):
        del lines[i]
    at = next((i + 1 for i, c in enumerate(code[:first]) if c.strip().startswith('package')), 0)
    lines[at:at] = moved
    return '\n'.join(lines)


def known_fixes(path, s):
    """Perbaikan untuk error yang sudah muncul di log."""
    name = path.name
    if name == 'Main.hx' and any('#end' in p[1] for p in analyze(s)[0]):
        if not re.search(r'#end\s*ClientPrefs\.loadDefaultKeys', s):
            s = re.sub(r'\n([ \t]*ClientPrefs\.loadDefaultKeys\(\);)', r'\n\t\t#end\n\1', s)
        if any('#end' in p[1] for p in analyze(s)[0]):
            s = re.sub(r'\n\}\s*$', '\n\t#end\n}\n', s)
    if name == 'GameOverScreens.hx':
        s = re.sub(r'^([ \t]*)DiscordClient\.shutdown\(\);',
                   r'\1#if DISCORD_ALLOWED DiscordClient.shutdown(); #end', s, flags=re.M)
    if name == 'ChartingState.hx':
        s = re.sub(r'(\n[ \t]*\})(\n[ \t]*\}\s*\n\s*strumLineNotes\.visible = quant\.visible)',
                   r'\1\n\t\t\t#end\2', s)
    return s


def main():
    root = pathlib.Path('source')
    if not root.is_dir():
        sys.exit('Folder "source" tidak ada. Jalankan dari folder utama repo.')

    fixed, report = [], []
    for path in sorted(root.rglob('*.hx')):
        old = path.read_text(encoding='utf-8', errors='surrogateescape')
        new = move_imports(known_fixes(path, old))
        # tambah #end hanya kalau posisi bisa ditentukan dari pola { } yang sama
        for line in sorted(analyze(new)[1], reverse=True):
            lines = new.split('\n')
            lines.insert(line, '#end')
            new = '\n'.join(lines)
        if new != old:
            path.write_text(new, encoding='utf-8', errors='surrogateescape')
            fixed.append(str(path))
        src = new.split('\n')
        for line, msg in analyze(new)[0]:
            near = src[line - 1].strip() if 0 < line <= len(src) else ''
            report.append(f'{path}:{line}: {msg}\n    {near}')

    out = ['DIPERBAIKI:'] + (fixed or ['(tidak ada)']) + ['', 'PERLU DICEK:'] + (report or ['(tidak ada)'])
    pathlib.Path('laporan.txt').write_text('\n'.join(out) + '\n', encoding='utf-8', errors='replace')
    print('\n'.join(out))

    if '--push' in sys.argv and fixed:
        subprocess.run(['git', 'add', '--'] + fixed, check=True)
        subprocess.run(['git', 'commit', '-m', 'Perbaiki error compile (fix_source.py)'], check=True)
        subprocess.run(['git', 'push'], check=True)


if __name__ == '__main__':
    main()
