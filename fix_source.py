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
        print(f"Tidak berubah (sudah benar / pola tidak ketemu): {path}")

# ---------- Pindah penyimpanan ke EXTERNAL (/storage/emulated/0/Funkin.avi) ----------
def fix_storage_external(t):
    # selalu pakai EXTERNAL, abaikan storagetype.txt lama
    t = t.replace(
        "var curStorageType:String = File.getContent(rootDir + 'storagetype.txt');",
        "var curStorageType:String = 'EXTERNAL';", 1)
    # folder tidak tersembunyi (tanpa titik)
    t = t.replace(
        "AndroidEnvironment.getExternalStorageDirectory() + '/.' + lime.app.Application.current.meta.get('file');",
        "AndroidEnvironment.getExternalStorageDirectory() + '/' + lime.app.Application.current.meta.get('file');", 1)
    t = t.replace("final EXTERNAL = forcedPath + '.' + fileLocal;",
                  "final EXTERNAL = forcedPath + fileLocal;", 1)
    # sisa template Psych Engine
    t = t.replace("final fileLocal = 'PsychEngine';", "final fileLocal = 'Funkin.avi';", 1)
    t = t.replace("com.yourname.psychengine", "com.demolitiondon96.funkinavi")
    return t

edit("source/mobile/backend/StorageUtil.hx", fix_storage_external)

# default pref juga EXTERNAL
edit("source/backend/data/ClientPrefs.hx",
     lambda t: re.sub(r"(public var storageType:String\s*=\s*)['\"]EXTERNAL_DATA['\"]",
                      r"\1'EXTERNAL'", t, count=1))

# log startup ditulis ke folder yang bisa dibuka lewat file manager
def fix_startup_log_path(t):
    return t.replace(
        "var d = AndroidContext.getExternalFilesDir();",
        'var d = AndroidEnvironment.getExternalStorageDirectory() + "/Funkin.avi";', 1)

edit("source/Main.hx", fix_startup_log_path)

if "--push" in sys.argv and changed:
    subprocess.run(["git", "add", *sorted(changed)], check=True)
    subprocess.run(["git", "commit", "-m", "Pindah penyimpanan ke EXTERNAL"], check=True)
    subprocess.run(["git", "push"], check=True)
