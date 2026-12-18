import re, subprocess, sys
from pathlib import Path

changed = set()

def edit(path, fn):
    p = Path(path)
    if not p.exists():
        print(f"SKIP (tidak ada): {path}")
        return
    old = p.read_text(encoding="utf-8")
    new = fn(old)
    if new != old:
        p.write_text(new, encoding="utf-8")
        changed.add(path)
        print(f"FIXED: {path}")
    else:
        print(f"Tidak berubah: {path}")

def rx(pattern, repl):
    return lambda t: re.sub(pattern, repl, t, count=1)

# 1-3. Kurung kurawal berlebih
edit("source/states/PlayState.hx",
     rx(r"(\n\t\}\n)\t\}(\s*\n\s*public var strumsBlocked)", r"\1\2"))
edit("source/states/editors/EditorPlayState.hx",
     rx(r"(\t\t\}\);\n)\t\t\}(\n\t\}\s*\n\s*private function onKeyPress)", r"\1\2"))
edit("source/states/options/GameplaySettingsSubState.hx",
     rx(r"(\t\}\n)\}(\s*\n\s*function onChangeVibration)", r"\1\2"))

# 4. MusicPlayer: #else menggantung
def fix_music(t):
    lines = t.split("\n")
    n_if = sum(1 for l in lines if l.strip().startswith("#if"))
    n_end = sum(1 for l in lines if l.strip().startswith("#end"))
    out, depth = [], 0
    for i, l in enumerate(lines):
        s = l.strip()
        if s.startswith("#if"):
            depth += 1
        elif s.startswith("#end"):
            depth -= 1
        elif s == "#else":
            nxt = next((x.strip() for x in lines[i + 1:] if x.strip()), "")
            if nxt == "}":
                if depth <= 0:
                    continue
                if n_if > n_end:
                    out.append(l)
                    out.append(l[:len(l) - len(l.lstrip())] + "#end")
                    depth -= 1
                    continue
        out.append(l)
    return "\n".join(out)

edit("source/gameObjects/ui/MusicPlayer.hx", fix_music)

# 5. project.xml: macro flash di paling atas, include('my.pack') dihapus
def fix_xml(t):
    t = re.sub(r"[ \t]*<haxeflag name=\"--macro\" value=\"(allowPackage\('flash'\)|include\('my\.pack'\))\" />[ \t]*\n", "", t)
    flag = ("\n\t<!-- Macro fix: harus paling atas -->\n"
            "\t<haxeflag name=\"--macro\" value=\"allowPackage('flash')\" />\n")
    return re.sub(r"(<app [^>]*?/>)", lambda m: m.group(1) + flag, t, count=1)

edit("project.xml", fix_xml)

# 6. import.hx: #end dari '#if !macro' dipindah ke paling bawah file
def fix_import(t):
    if "//IMPORT_GUARD_FIXED" in t:
        return t
    new, n = re.subn(r"(using StringTools;)[ \t]*\r?\n[ \t]*#end[ \t]*(\r?\n)", r"\1\2", t, count=1)
    if n == 0:
        print("import.hx: pola 'using StringTools; #end' tidak ketemu, tidak diubah")
        return t
    return "//IMPORT_GUARD_FIXED\n" + new.rstrip("\n") + "\n\n#end\n"

edit("source/import.hx", fix_import)

# 7. Laporan #if / #end tidak seimbang (info saja)
skip = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', re.S)
print("\n== Cek #if / #end ==")
for f in Path("source").rglob("*.hx"):
    code = skip.sub("", f.read_text(errors="ignore"))
    a = len(re.findall(r"#if\b", code))
    b = len(re.findall(r"#end\b", code))
    if a != b:
        print(f"TIDAK SEIMBANG: {f} (#if={a}, #end={b})")

if "--push" in sys.argv and changed:
    subprocess.run(["git", "add", *sorted(changed)], check=True)
    subprocess.run(["git", "commit", "-m", "Fix source: import guard, macro flash, #else"], check=True)
    subprocess.run(["git", "push"], check=True)
