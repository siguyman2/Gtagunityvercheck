import re, zipfile, tkinter as tk
from tkinter import filedialog

PATTERN = re.compile(rb"(?<![\d.])(20[1-3]\d|6000)\.\d+\.\d+[abfp]\d+")

def inspect(path):
    out = []
    with zipfile.ZipFile(path) as apk:
        names = apk.namelist()
        archs = sorted({n.split("/")[1] for n in names if n.startswith("lib/") and n.endswith(".so")})
        out.append("Architectures: " + (", ".join(archs) or "none found"))
        if any(n.endswith("/libil2cpp.so") for n in names):
            out.append("Backend: IL2CPP")
        elif any("assets/bin/Data/Managed/" in n and n.endswith(".dll") for n in names):
            out.append("Backend: Mono")
        else:
            out.append("Backend: not identified")
        found = False
        for n in names:
            if not n.startswith("assets/bin/Data/"):
                continue
            base = n.rsplit("/", 1)[-1]
            if not (base.startswith(("globalgamemanagers", "data.unity3d", "level", "sharedassets", "mainData"))):
                continue
            with apk.open(n) as f:
                m = PATTERN.search(f.read(4096))
            if m:
                out.append(f"Unity {m.group().decode()}  ({n})")
                found = True
        if not found:
            out.append("Unity version: not found")
    return "\n".join(out)

def choose():
    path = filedialog.askopenfilename(filetypes=[("APK files", "*.apk")])
    if not path:
        return
    try:
        result = inspect(path)
    except (OSError, zipfile.BadZipFile) as e:
        result = f"Could not read APK: {e}"
    box.delete("1.0", "end")
    box.insert("end", result)

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Gtag Unity Version Checker")
    root.configure(bg="#111418")
    tk.Button(root, text="Choose APK", command=choose, bg="#1f6f43", fg="white").pack(pady=10)
    box = tk.Text(root, width=80, height=18, bg="#1b2027", fg="#e8eef2")
    box.pack(padx=10, pady=(0, 10))
    root.mainloop()
