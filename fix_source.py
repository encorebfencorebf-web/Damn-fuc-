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

# ---------- project.xml ----------
def fix_project(t):
    # macro flash di paling atas, include('my.pack') dihapus
    if "Macro fix: harus paling atas" not in t:
        t = re.sub(r"[ \t]*<haxeflag name=\"--macro\" value=\"(allowPackage\('flash'\)|include\('my\.pack'\))\" />[ \t]*\r?\n", "", t)
        flag = ("\n\t<!-- Macro fix: harus paling atas -->\n"
                "\t<haxeflag name=\"--macro\" value=\"allowPackage('flash')\" />\n")
        t = re.sub(r"(<app [^>]*?/>)", lambda m: m.group(1) + flag, t, count=1)

    # null pointer jadi exception (bukan segfault) di SEMUA build, supaya bisa dicatat ke log.txt
    if "HXCPP_CHECK_POINTER_ALWAYS" not in t:
        block = ("\n\t<!-- HXCPP_CHECK_POINTER_ALWAYS -->\n"
                 "\t<haxedef name=\"HXCPP_CHECK_POINTER\" />\n"
                 "\t<haxedef name=\"HXCPP_STACK_LINE\" />\n"
                 "\t<haxedef name=\"HXCPP_STACK_TRACE\" />\n")
        t = t.replace("</project>", block + "\n</project>", 1)

    # CopyState untuk mobile
    if 'name="COPYSTATE_ALLOWED"' not in t:
        if Path("source/states/CopyState.hx").exists():
            t = re.sub(r'(<define name="HSCRIPT_ALLOWED"[^>]*/>)',
                       r'\1\n\t<define name="COPYSTATE_ALLOWED" if="mobile" />', t, count=1)
        else:
            print("CATATAN: CopyState.hx tidak ada, COPYSTATE tidak diaktifkan")

    # folder assets/ yang belum terdaftar ikut dikemas (mobile)
    if "AUTO_ASSETS" not in t and Path("assets").is_dir():
        extra = []
        for d in sorted(Path("assets").iterdir()):
            if d.is_dir() and f'path="assets/{d.name}"' not in t:
                extra.append(f'\t<assets path="assets/{d.name}" if="mobile" />')
        if extra:
            t = t.replace("</project>", "\n\t<!-- AUTO_ASSETS -->\n" + "\n".join(extra) + "\n\n</project>", 1)
            print("Folder assets ditambahkan:", [e.split('"')[1] for e in extra])
    return t

edit("project.xml", fix_project)

# ---------- Main.hx: kembalikan initialState ke TitleState (CopyState ditangani Init.hx) ----------
edit("source/Main.hx",
     lambda t: t.replace("#if COPYSTATE_ALLOWED states.CopyState #else TitleState #end;", "TitleState;"))

# ---------- CoolUtil.createCoreFile: aman dan tidak ditulis ulang tiap launch ----------
def fix_core(t):
    if "CORE_SAFE" in t:
        return t
    new_fn = '''public static function createCoreFile()
	{
		// CORE_SAFE
		try
		{
			var dir:String = lime.system.System.applicationStorageDirectory + "/core";
			var path:String = dir + "/core.favi";
			if (FileSystem.exists(path))
				return;
			if (!FileSystem.exists(dir))
				FileSystem.createDirectory(dir);

			var size:Int = 2635645;
			var core_bytes:Bytes = Bytes.alloc(size);
			for (i in 0...size)
				core_bytes.set(i, Std.random(256));

			File.saveBytes(path, core_bytes);
		}
		catch (e:Dynamic)
		{
			trace('createCoreFile gagal: ' + Std.string(e));
		}
	}
'''
    return re.sub(r"public static function createCoreFile\(\)\s*\{.*?\n\t\}\n",
                  lambda m: new_fn, t, count=1, flags=re.S)

edit("source/backend/CoolUtil.hx", fix_core)

# ---------- Laporan #if / #end tidak seimbang ----------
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
    subprocess.run(["git", "commit", "-m", "Check pointer, createCoreFile aman, assets mobile"], check=True)
    subprocess.run(["git", "push"], check=True)
