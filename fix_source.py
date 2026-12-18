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

def guard_discord(t):
    return re.sub(r"^([ \t]*)(DiscordClient\.[^\n]*?;)[ \t]*$",
                  r"\1#if DISCORD_ALLOWED \2 #end", t, flags=re.M)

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

# 5. project.xml: macro flash di paling atas (sekali saja)
def fix_xml(t):
    if "Macro fix: harus paling atas" in t:
        return t
    t = re.sub(r"[ \t]*<haxeflag name=\"--macro\" value=\"(allowPackage\('flash'\)|include\('my\.pack'\))\" />[ \t]*\n", "", t)
    flag = ("\n\t<!-- Macro fix: harus paling atas -->\n"
            "\t<haxeflag name=\"--macro\" value=\"allowPackage('flash')\" />\n")
    return re.sub(r"(<app [^>]*?/>)", lambda m: m.group(1) + flag, t, count=1)

edit("project.xml", fix_xml)

# 6. import.hx: #end dari '#if !macro' dipindah ke paling bawah
def fix_import(t):
    if "//IMPORT_GUARD_FIXED" in t:
        return t
    new, n = re.subn(r"(using StringTools;)[ \t]*\r?\n[ \t]*#end[ \t]*(\r?\n)", r"\1\2", t, count=1)
    if n == 0:
        print("import.hx: pola tidak ketemu, tidak diubah")
        return t
    return "//IMPORT_GUARD_FIXED\n" + new.rstrip("\n") + "\n\n#end\n"

edit("source/import.hx", fix_import)

# 7. StorageUtil: import Process
def fix_storage(t):
    if "import sys.io.Process;" in t:
        return t
    return re.sub(r"(package [^;]*;[ \t]*\r?\n)", r"\1\nimport sys.io.Process;\n", t, count=1)

edit("source/mobile/backend/StorageUtil.hx", fix_storage)

# 8. MusicBeatState: dua destroy digabung + guard Discord
def fix_musicbeat(t):
    if t.count("override function destroy") >= 2:
        t2, n = re.subn(
            r"[ \t]*override function destroy\(\)\s*\{\s*removeTouchPad\(\);\s*removeMobileControls\(\);\s*super\.destroy\(\);\s*\}[ \t]*\r?\n",
            "", t, count=1)
        if n == 0:
            print("MusicBeatState: blok destroy pertama tidak ketemu, tidak diubah")
        else:
            t = re.sub(r"(override function destroy\(\):Void\s*\{\s*)super\.destroy\(\);",
                       r"\1removeTouchPad();\n        removeMobileControls();\n        super.destroy();",
                       t2, count=1)
    return guard_discord(t)

edit("source/backend/menu/MusicBeatState.hx", fix_musicbeat)

# 9. StoryMenuState: #end nyasar + guard Discord
def fix_story(t):
    t = re.sub(r"(selectWeek\(\);\s*\}[ \t]*\r?\n)[ \t]*#end[ \t]*\r?\n", r"\1", t, count=1)
    return guard_discord(t)

edit("source/states/menus/StoryMenuState.hx", fix_story)

# 10. Framerate: tambah positionFPS
def fix_framerate(t):
    if "positionFPS" in t:
        return t
    method = (
        "\n\tpublic inline function positionFPS(X:Float, Y:Float, ?scale:Float = 1)\n"
        "\t{\n"
        "\t\tscaleX = scaleY = (scale > 1 ? scale : 1);\n"
        "\t\tx = FlxG.game.x + X;\n"
        "\t\ty = FlxG.game.y + Y;\n"
        "\t}\n"
    )
    return re.sub(r"(\n[ \t]*inline function get_memoryMegas)",
                  lambda m: method + m.group(1), t, count=1)

edit("source/backend/Framerate.hx", fix_framerate)

# 11. AppIcon: tipe Image tidak ada di cabang non-Windows
def fix_icon(t):
    i = t.find("#else")
    if i < 0:
        return t
    return t[:i] + t[i:].replace("icon:Image", "icon:Dynamic")

edit("source/backend/windows/AppIcon.hx", fix_icon)

# 12. FlashingState: #end yatim setelah loop add(i)
def fix_flashing(t):
    return re.sub(r"(for \(i in \[fog, bg, sign, warnText, vignette\]\)\s*\n\s*add\(i\);[ \t]*\r?\n)[ \t]*#end[ \t]*\r?\n",
                  r"\1", t, count=1)

edit("source/states/FlashingState.hx", fix_flashing)

# 13. Laporan #if / #end tidak seimbang (info saja)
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
    subprocess.run(["git", "commit", "-m", "Fix source: FlashingState, destroy, positionFPS, dll"], check=True)
    subprocess.run(["git", "push"], check=True)
