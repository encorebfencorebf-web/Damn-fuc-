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
    # 1. macro flash dipindah ke atas, include('my.pack') dihapus
    if "Macro fix: harus paling atas" not in t:
        t = re.sub(r"[ \t]*<haxeflag name=\"--macro\" value=\"(allowPackage\('flash'\)|include\('my\.pack'\))\" />[ \t]*\r?\n", "", t)
        flag = ("\n\t<!-- Macro fix: harus paling atas -->\n"
                "\t<haxeflag name=\"--macro\" value=\"allowPackage('flash')\" />\n")
        t = re.sub(r"(<app [^>]*?/>)", lambda m: m.group(1) + flag, t, count=1)

    # 2. COPYSTATE_ALLOWED untuk mobile
    if 'name="COPYSTATE_ALLOWED"' not in t:
        if Path("source/states/CopyState.hx").exists():
            t = re.sub(r'(<define name="HSCRIPT_ALLOWED"[^>]*/>)',
                       r'\1\n\t<define name="COPYSTATE_ALLOWED" if="mobile" />', t, count=1)
        else:
            print("CATATAN: CopyState.hx tidak ada, COPYSTATE tidak diaktifkan")

    # 3. folder assets/ yang belum terdaftar ikut dikemas (khusus mobile)
    if "AUTO_ASSETS" not in t and Path("assets").is_dir():
        extra = []
        for d in sorted(Path("assets").iterdir()):
            if not d.is_dir():
                continue
            if f'path="assets/{d.name}"' in t:
                continue
            extra.append(f'\t<assets path="assets/{d.name}" if="mobile" />')
        if extra:
            block = "\n\t<!-- AUTO_ASSETS -->\n" + "\n".join(extra) + "\n"
            t = t.replace("</project>", block + "\n</project>", 1)
            print("Folder assets ditambahkan:", [e.split('"')[1] for e in extra])
    return t

edit("project.xml", fix_project)

# ---------- Main.hx: mulai dari CopyState di mobile ----------
def fix_main(t):
    if "states.CopyState #else" in t:
        return t
    return t.replace(
        "TitleState; // The FlxState the game starts with.",
        "#if COPYSTATE_ALLOWED states.CopyState #else TitleState #end; // The FlxState the game starts with.", 1)

edit("source/Main.hx", fix_main)

# ---------- FileLog harus punya write() statis: pastikan file ada ----------
if not Path("source/backend/FileLog.hx").exists():
    print("PERINGATAN: source/backend/FileLog.hx tidak ada. Jalankan patch FileLog dari jawaban sebelumnya, "
          "atau hapus baris backend.FileLog.write di CopyState.hx")

if "--push" in sys.argv and changed:
    subprocess.run(["git", "add", *sorted(changed)], check=True)
    subprocess.run(["git", "commit", "-m", "Aktifkan CopyState, kemas assets mobile"], check=True)
    subprocess.run(["git", "push"], check=True)
