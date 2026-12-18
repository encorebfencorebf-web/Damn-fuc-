import re, subprocess, sys
from pathlib import Path

FIXES = [
    # PlayState: hapus } ganda sebelum strumsBlocked
    ("source/states/PlayState.hx",
     r"(\n\t\}\n)\t\}(\s*\n\s*public var strumsBlocked)",
     r"\1\2"),
    # EditorPlayState: hapus } ekstra sebelum onKeyPress
    ("source/states/editors/EditorPlayState.hx",
     r"(\t\t\}\);\n)\t\t\}(\n\t\}\s*\n\s*private function onKeyPress)",
     r"\1\2"),
    # GameplaySettingsSubState: hapus } yang menutup class terlalu awal
    ("source/states/options/GameplaySettingsSubState.hx",
     r"(\t\}\n)\}(\s*\n\s*function onChangeVibration)",
     r"\1\2"),
]

changed = []
for path, pattern, repl in FIXES:
    p = Path(path)
    if not p.exists():
        print(f"SKIP (tidak ada): {path}")
        continue
    text = p.read_text(encoding="utf-8")
    new, n = re.subn(pattern, repl, text, count=1)
    if n:
        p.write_text(new, encoding="utf-8")
        changed.append(path)
        print(f"FIXED: {path}")
    else:
        print(f"Tidak cocok / sudah benar: {path}")

if "--push" in sys.argv and changed:
    subprocess.run(["git", "add", *changed], check=True)
    subprocess.run(["git", "commit", "-m", "Fix kurung kurawal berlebih"], check=True)
    subprocess.run(["git", "push"], check=True)
