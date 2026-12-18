import re, subprocess, sys
from pathlib import Path

changed = set()

def edit(path, fn):
    p = Path(path)
    if not p.exists():
        print(f"SKIP (tidak ada): {path}")
        return
    old = p.read_text(encoding="utf-8", errors="ignore")
    new = fn(old)
    if new != old:
        p.write_text(new, encoding="utf-8")
        changed.add(str(path))
        print(f"FIXED: {path}")
    else:
        print(f"Tidak berubah: {path}")

# ---------- 1. FileLog: tulis semua trace + error ke log.txt ----------
filelog = r'''package backend;

#if sys
import sys.FileSystem;
import sys.io.File;
#end

class FileLog
{
	public static var path:String = null;

	public static function init():Void
	{
		#if sys
		var dirs:Array<String> = [];
		#if mobile
		try { dirs.push(mobile.backend.StorageUtil.getStorageDirectory()); } catch (e:Dynamic) {}
		dirs.push(lime.system.System.applicationStorageDirectory);
		#else
		dirs.push(Sys.getCwd());
		#end

		for (dir in dirs)
		{
			try
			{
				if (!FileSystem.exists(dir)) FileSystem.createDirectory(dir);
				var p:String = dir + "log.txt";
				File.saveContent(p, "=== Funkin.avi log " + Date.now().toString() + " ===\n");
				path = p;
				break;
			}
			catch (e:Dynamic) {}
		}
		if (path == null) return;

		var oldTrace = haxe.Log.trace;
		haxe.Log.trace = function(v:Dynamic, ?infos:haxe.PosInfos):Void
		{
			write(haxe.Log.formatOutput(v, infos));
			oldTrace(v, infos);
		};

		write("log path: " + path);
		write("cwd: " + Sys.getCwd());
		write("assets folder exists: " + FileSystem.exists(Sys.getCwd() + "assets"));
		write("mods folder exists: " + FileSystem.exists(Sys.getCwd() + "mods"));
		#if COPYSTATE_ALLOWED
		write("COPYSTATE_ALLOWED: ya");
		#else
		write("COPYSTATE_ALLOWED: TIDAK");
		#end
		#end
	}

	public static function write(s:String):Void
	{
		#if sys
		if (path == null) return;
		try
		{
			var f = File.append(path, false);
			f.writeString(s + "\n");
			f.close();
		}
		catch (e:Dynamic) {}
		#end
	}

	public static function onUncaught(e:openfl.events.UncaughtErrorEvent):Void
	{
		write("UNCAUGHT ERROR: " + Std.string(e.error));
		for (item in haxe.CallStack.exceptionStack(true))
			write("  " + Std.string(item));
	}
}
'''
fp = Path("source/backend/FileLog.hx")
fp.write_text(filelog, encoding="utf-8")
changed.add(str(fp))
print("FIXED: source/backend/FileLog.hx ditulis")

# ---------- 2. Main.hx: aktifkan FileLog ----------
def fix_main(t):
    if "FileLog.init" in t:
        return t
    return t.replace(
        "backend.CrashHandler.init();",
        "backend.CrashHandler.init();\n"
        "\t\tbackend.FileLog.init();\n"
        "\t\topenfl.Lib.current.loaderInfo.uncaughtErrorEvents.addEventListener(openfl.events.UncaughtErrorEvent.UNCAUGHT_ERROR, backend.FileLog.onUncaught);\n"
        "\t\ttrace('Main.new selesai init');", 1)

edit("source/Main.hx", fix_main)

# ---------- 3. project.xml: aktifkan COPYSTATE_ALLOWED untuk mobile ----------
def fix_copystate(t):
    if 'name="COPYSTATE_ALLOWED"' in t:
        return t
    if not Path("source/states/CopyState.hx").exists():
        print("CATATAN: source/states/CopyState.hx tidak ada, COPYSTATE tidak diaktifkan")
        return t
    return t.replace(
        '<define name="IRIS_DEBUG"/>',
        '<define name="IRIS_DEBUG"/>\n\t<define name="COPYSTATE_ALLOWED" if="mobile" />', 1)

edit("project.xml", fix_copystate)

if "--push" in sys.argv and changed:
    subprocess.run(["git", "add", *sorted(changed)], check=True)
    subprocess.run(["git", "commit", "-m", "Tambah FileLog dan COPYSTATE_ALLOWED"], check=True)
    subprocess.run(["git", "push"], check=True)
