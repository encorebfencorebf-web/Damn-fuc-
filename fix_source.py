import re, subprocess, sys
from pathlib import Path

changed = set()

def edit(path, fn, quiet=False):
    p = Path(path)
    if not p.exists():
        if not quiet:
            print(f"SKIP (tidak ada): {path}")
        return
    old = p.read_text(encoding="utf-8", errors="ignore")
    new = fn(old)
    if new != old:
        p.write_text(new, encoding="utf-8")
        changed.add(str(path))
        print(f"FIXED: {path}")
    elif not quiet:
        print(f"Tidak berubah: {path}")

def rx(pattern, repl, flags=0):
    return lambda t: re.sub(pattern, repl, t, count=1, flags=flags)

# ---------- 1-3. Kurung kurawal berlebih ----------
edit("source/states/PlayState.hx",
     rx(r"(\n\t\}\n)\t\}(\s*\n\s*public var strumsBlocked)", r"\1\2"))
edit("source/states/editors/EditorPlayState.hx",
     rx(r"(\t\t\}\);\n)\t\t\}(\n\t\}\s*\n\s*private function onKeyPress)", r"\1\2"))
edit("source/states/options/GameplaySettingsSubState.hx",
     rx(r"(\t\}\n)\}(\s*\n\s*function onChangeVibration)", r"\1\2"))

# GameplaySettingsSubState: tambah } penutup class jika kurang tepat satu
def fix_gameplay_end(t):
    code = re.sub(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', '', t, flags=re.S)
    diff = code.count("{") - code.count("}")
    if diff == 1:
        return t.rstrip() + "\n}\n"
    if diff != 0:
        print(f"GameplaySettingsSubState: selisih kurung = {diff}, tidak diubah")
    return t

edit("source/states/options/GameplaySettingsSubState.hx", fix_gameplay_end)

# ---------- 4. MusicPlayer: playbackRate + setPlaybackRate ----------
def fix_music(t):
    if "function setPlaybackRate" in t:
        return t
    t = re.sub(r"(\n[ \t]*var wasPlaying:Bool;)",
               r"\1\n\n\tpublic var playbackRate:Float = 1;", t, count=1)
    method = (
        "\tfunction setPlaybackRate()\n"
        "\t{\n"
        "\t\tFlxG.sound.music.pitch = playbackRate;\n"
        "\t\tif (FreeplayState.vocals != null) FreeplayState.vocals.pitch = playbackRate;\n"
        "\t\tif (FreeplayState.vocalsOpp != null) FreeplayState.vocalsOpp.pitch = playbackRate;\n"
        "\t}\n\n"
    )
    return re.sub(r"([ \t]*function setVocalsTime)",
                  lambda m: method + m.group(1), t, count=1)

edit("source/gameObjects/ui/MusicPlayer.hx", fix_music)

# ---------- 5. project.xml: macro flash di paling atas ----------
def fix_xml(t):
    if "Macro fix: harus paling atas" in t:
        return t
    t = re.sub(r"[ \t]*<haxeflag name=\"--macro\" value=\"(allowPackage\('flash'\)|include\('my\.pack'\))\" />[ \t]*\n", "", t)
    flag = ("\n\t<!-- Macro fix: harus paling atas -->\n"
            "\t<haxeflag name=\"--macro\" value=\"allowPackage('flash')\" />\n")
    return re.sub(r"(<app [^>]*?/>)", lambda m: m.group(1) + flag, t, count=1)

edit("project.xml", fix_xml)

# ---------- 6. import.hx: #end dipindah ke paling bawah ----------
def fix_import(t):
    if "//IMPORT_GUARD_FIXED" in t:
        return t
    new, n = re.subn(r"(using StringTools;)[ \t]*\r?\n[ \t]*#end[ \t]*(\r?\n)", r"\1\2", t, count=1)
    if n == 0:
        print("import.hx: pola tidak ketemu, tidak diubah")
        return t
    return "//IMPORT_GUARD_FIXED\n" + new.rstrip("\n") + "\n\n#end\n"

edit("source/import.hx", fix_import)

# ---------- 7. StorageUtil: import Process ----------
def fix_storage(t):
    if "import sys.io.Process;" in t:
        return t
    return re.sub(r"(package [^;]*;[ \t]*\r?\n)", r"\1\nimport sys.io.Process;\n", t, count=1)

edit("source/mobile/backend/StorageUtil.hx", fix_storage)

# ---------- 8. MusicBeatState: dua destroy digabung ----------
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
    return t

edit("source/backend/menu/MusicBeatState.hx", fix_musicbeat)

# ---------- 9. StoryMenuState: #end nyasar ----------
edit("source/states/menus/StoryMenuState.hx",
     rx(r"(selectWeek\(\);\s*\}[ \t]*\r?\n)[ \t]*#end[ \t]*\r?\n", r"\1"))

# ---------- 10. Framerate: positionFPS ----------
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

# ---------- 11. AppIcon: tipe Image di cabang non-Windows ----------
def fix_icon(t):
    i = t.find("#else")
    if i < 0:
        return t
    return t[:i] + t[i:].replace("icon:Image", "icon:Dynamic")

edit("source/backend/windows/AppIcon.hx", fix_icon)

# ---------- 12. FlashingState: #end yatim ----------
edit("source/states/FlashingState.hx",
     rx(r"(for \(i in \[fog, bg, sign, warnText, vignette\]\)\s*\n\s*add\(i\);[ \t]*\r?\n)[ \t]*#end[ \t]*\r?\n", r"\1"))

# ---------- 13. VisualsUISubState: #end yatim ----------
edit("source/states/options/VisualsUISubState.hx",
     rx(r"('debugInfo',\s*'bool',\s*false\);\s*addOption\(option\);[ \t]*\r?\n)[ \t]*#end[ \t]*\r?\n", r"\1"))

# ---------- 14. DiscordClient pengganti untuk non-desktop ----------
stub = """package backend;

class DiscordStub
{
	public static var isInitialized:Bool = false;
	public static var discordName:String = "None";
	public static function prepare():Void {}
	public static function shutdown():Void {}
	public static function resetClientID():Void {}
	public static function changePresence(?a:Dynamic, ?b:Dynamic, ?c:Dynamic, ?d:Dynamic, ?e:Dynamic, ?f:Dynamic):Void {}
}
"""
sp = Path("source/backend/DiscordStub.hx")
if not sp.exists():
    sp.write_text(stub, encoding="utf-8")
    changed.add(str(sp))
    print("FIXED: source/backend/DiscordStub.hx dibuat")

def fix_import_discord(t):
    if "DiscordStub" in t:
        return t
    return t.replace("using StringTools;",
        "using StringTools;\n\n#if !desktop\nimport backend.DiscordStub as DiscordClient;\n#end", 1)

edit("source/import.hx", fix_import_discord)

# ---------- 15. PlayState: detailsText dipakai di luar #if DISCORD_ALLOWED ----------
edit("source/states/PlayState.hx",
     rx(r'#if DISCORD_ALLOWED([ \t]*\r?\n[ \t]*// Discord RPC variables.*?var detailsPausedText:String = "";[ \t]*\r?\n)[ \t]*#end',
        r"\1", re.S))

# ---------- 16. Transparency: method kosong untuk non-Windows ----------
def fix_transparency(t):
    if "getWindowsTransparent" in t.split("#else")[-1]:
        return t
    return re.sub(r"(#else\s*class Transparency\s*\{)(\s*\})",
                  lambda m: m.group(1) +
                  "\n\tstatic public function getWindowsTransparent(res:Int = 0) return res;"
                  "\n\tstatic public function getWindowsbackward(res:Int = 0) return res;\n}",
                  t, count=1)

edit("source/backend/windows/Transparency.hx", fix_transparency)

# ---------- 17. PauseScreens: yourName di luar #if desktop ----------
edit("source/substates/PauseScreens.hx",
     rx(r'#if desktop\s*\n([ \t]*public static var getPropertyFromDesktop[^\n]*\n)[ \t]*public static var yourName = Sys\.environment\(\)\["USERNAME"\];[ \t]*\r?\n[ \t]*#end',
        lambda m: 'public static var yourName:String = #if desktop Sys.environment()["USERNAME"] #else "Player" #end;\n'
                  '\t#if desktop\n' + m.group(1) + '\t#end'))

# ---------- 18. OptionsState: mutex ----------
def fix_options_mutex(t):
    if "var mutex" in t:
        return t
    return t.replace("public static var onPlayState:Bool = false;",
        "public static var onPlayState:Bool = false;\n\n\t#if (target.threaded)\n\tvar mutex:Mutex = new Mutex();\n\t#end", 1)

edit("source/states/options/OptionsState.hx", fix_options_mutex)

# ---------- 19. BaseOptionsMenu: hapus bagian keybind (Option tidak punya defaultKeys) ----------
edit("source/states/options/BaseOptionsMenu.hx",
     rx(r"[ \t]*leOption\.setValue\(!Controls\.instance\.controllerMode \? leOption\.defaultKeys\.keyboard : leOption\.defaultKeys\.gamepad\);[ \t]*\r?\n[ \t]*updateBind\(leOption\);[ \t]*\r?\n", ""))

# ---------- 20. Laporan #if / #end tidak seimbang ----------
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
    subprocess.run(["git", "commit", "-m", "Fix source: Discord stub, Transparency, mutex, yourName, detailsText"], check=True)
    subprocess.run(["git", "push"], check=True)
