# -*- coding: utf-8 -*-
"""
Patch Pawitra_DNS30_z16_v9.html -> Pawitra_DNS30_z16_v10_lean.html
Jalankan di Pydroid 3 (tombol Run). File v9 TIDAK diubah/dihapus;
hasil ditulis sebagai file baru di folder yang sama.

Kalau file v9 tidak ditemukan otomatis, isi INPUT_PATH di bawah.
"""
import os, re, sys

INPUT_PATH = ""   # contoh: "/storage/emulated/0/Download/Pawitra_DNS30_z16_v9.html"
IN_NAME = "Pawitra_DNS30_z16_v9.html"
OUT_NAME = "Pawitra_DNS30_z16_v10_lean.html"


def find_input():
    if INPUT_PATH and os.path.isfile(INPUT_PATH):
        return INPUT_PATH
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        return sys.argv[1]
    dirs = []
    try:
        dirs.append(os.path.dirname(os.path.abspath(__file__)))
    except NameError:
        pass
    dirs += [os.getcwd(),
             "/storage/emulated/0/Download", "/storage/emulated/0/Downloads",
             "/storage/emulated/0/Documents", "/storage/emulated/0",
             "/sdcard/Download", "/sdcard", os.path.expanduser("~")]
    for d in dirs:
        p = os.path.join(d, IN_NAME)
        if os.path.isfile(p):
            return p
    # pencarian lebih dalam (maks. 3 tingkat) di penyimpanan internal
    for root in ("/storage/emulated/0", "/sdcard"):
        if not os.path.isdir(root):
            continue
        base = root.rstrip("/").count("/")
        for r, ds, fs in os.walk(root):
            if r.count("/") - base >= 3:
                ds[:] = []
            if IN_NAME in fs:
                return os.path.join(r, IN_NAME)
    return None


def need(cond, msg):
    if not cond:
        raise SystemExit("GAGAL: " + msg + "\nFile v9 tidak berubah.")


def main():
    src = find_input()
    need(src, "%s tidak ditemukan. Isi INPUT_PATH di bagian atas skrip." % IN_NAME)
    dst = os.path.join(os.path.dirname(src), OUT_NAME)
    need(os.path.abspath(src) != os.path.abspath(dst), "nama keluaran sama dengan masukan")
    print("Membaca:", src)
    with open(src, encoding="utf-8", newline="") as f:
        t = f.read()
    n0 = len(t)

    # ---- 1. data gambar yang dibuang
    def sub1(pat, rep, text, flags=0, label=""):
        out, c = re.subn(pat, rep, text, count=1, flags=flags)
        need(c == 1, "pola tidak ditemukan: " + (label or pat[:40]))
        return out

    t = sub1(r'"tc":"data:[^"]*",', "", t, label="tc")
    t = sub1(r',"sc2":"data:[^"]*"', "", t, label="sc2")
    t = sub1(r',"ix1":"data:[^"]*"', "", t, label="ix1")
    t = sub1(r'<script>/\* Esri World Imagery.*?</script>', "", t, re.S, "esri")
    t = sub1(r'(?:lrm|svf):"[^"]*",?', "", t, label="lrm")
    t = sub1(r'(?:lrm|svf):"[^"]*",?', "", t, label="svf")

    # ---- 2. modul skrip yang dibuang
    for i in ["geo-data", "geo", "lit-data", "lit",
              "vec-data", "vec-poly", "vec-line", "excl"]:
        t = sub1(r'<script id="%s">.*?</script>\n?' % re.escape(i), "", t, re.S, "modul " + i)

    # ---- 3. edit baris kode
    L = t.split("\n")
    out = []
    i = 0
    seen = set()

    def mark(k):
        seen.add(k)

    while i < len(L):
        l = L[i]
        if l.startswith('<div id="cmpl"'):
            mark("cmpl"); i += 1; continue
        if (l.startswith("// ---- pembanding") or l.startswith("const cmpFit=")
                or l.startswith("const CMAP=") or l.startswith("const cmpSync=")):
            mark("cmp"); i += 1; continue
        if l.startswith("LEGX.lrm="):
            mark("legx2"); i += 1; continue
        if (l.startswith("document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('#cmpbtn')")
                or l.startswith("{const bar=document.getElementById('cmpl')")):
            mark("cmph"); i += 1; continue
        if l.startswith("const IXP=Promise.all"):
            l = "const IXP=loadIx(X.ix).then(r=>{IXA[0]=r});"; mark("ixp")
        elif l.startswith("const ixAt="):
            a = l.replace("const A=IXA[0],B=IXA[1];if(!A||!B)return null;",
                          "const A=IXA[0];if(!A)return null;")
            a = re.sub(r"a=iv\(A\.V\[i\]\),b=iv\(A\.W\[i\]\),p=iv\(B\.V\[i\]\),"
                       r"q=iv\(B\.W\[i\]\);return\[a,b,p,q,a-p\]", "a=iv(A.V[i]);return[a]", a)
            need("return[a]" in a, "ixAt")
            l = a; mark("ixat")
        elif l.startswith("const ixTxt="):
            l = "const ixTxt=(x,z)=>IXA[0]?' \u00b7 NDVI '+ixF(x,z,0):'';"; mark("ixtxt")
        elif l.startswith("const LGM="):
            l = "const LGM={nd2:[0,'NDVI \u00b7 14 Oct 2026']},LGT=[[-.2,0,.45,.9]];"; mark("lgm")
        elif l.startswith("const LEGX={slp:"):
            need(i + 1 < len(L) and L[i + 1].startswith("asp:["), "LEGX asp")
            l = l.rstrip()
            need(l.endswith(","), "LEGX slp")
            out.append(l[:-1]); out.append("};"); i += 2; mark("legx"); continue
        elif l.startswith("const BASES="):
            idx = [(m.start(), m.group(1)) for m in
                   re.finditer(r"(?:^const BASES=\{|,)([a-z0-9]+):\{s:", l)]
            ents = {}
            for j, (p, k) in enumerate(idx):
                e = l[p: idx[j + 1][0] if j + 1 < len(idx) else len(l)]
                e = e[len("const BASES={"):] if e.startswith("const BASES={") else e[1:]
                if j + 1 == len(idx):
                    e = e[:-2]
                ents[k] = e
            keep = ["hn2", "tc2", "nd2", "slp", "mdh", "dem"]
            need(all(k in ents for k in keep), "BASES kunci hilang")
            ents["tc2"] = ents["tc2"].replace("s:'S2 RGB 14 Oct'", "s:'S2 sRGB 14 Oct'")
            l = "const BASES={" + ",".join(ents[k] for k in keep) + "};"; mark("bases")
        elif l.startswith("const setBase="):
            need(";cmpSync(k)" in l, "setBase")
            l = l.replace(";cmpSync(k)", ""); mark("setbase")
        if "id=cmpbtn" in l:
            l2 = re.sub(r"<button id=cmpbtn[^>]*>[^<]*</button>", "", l)
            need(l2 != l, "cmpbtn"); l = l2; mark("cmpbtn")
        if "['NDVI OCT','\u2014','',1]" in l:
            l = l.replace("['NDVI OCT','\u2014','',1],['NDWI OCT','\u2014','',1],"
                          "['NDVI AUG','\u2014','',1],['\u0394NDVI','\u2014','',1]",
                          "['NDVI OCT','\u2014','',2]"); mark("pinfo0")
        if "['NDVI OCT',ixF(x,z,0),'',1]" in l:
            l = l.replace("['NDVI OCT',ixF(x,z,0),'',1],['NDWI OCT',ixF(x,z,1),'',1],"
                          "['NDVI AUG',ixF(x,z,2),'',1],['\u0394NDVI',ixF(x,z,4),'',1]",
                          "['NDVI OCT',ixF(x,z,0),'',2]"); mark("pinfo1")
        out.append(l)
        i += 1
    for k in ["cmpl", "cmp", "legx2", "cmph", "ixp", "ixat", "ixtxt", "lgm",
              "legx", "bases", "setbase", "cmpbtn", "pinfo0", "pinfo1"]:
        need(k in seen, "bagian kode tidak ditemukan: " + k)
    t = "\n".join(out)

    # ---- 4. urutan panel + teks sumber
    a = t.find("const P=['Render mode'")
    need(a >= 0, "daftar urutan panel")
    b = t.index("];", a)
    t = (t[:a] + "const P=['Render mode','Base imagery','Moisture','Land cover','RBI',"
         "'Points of interest','Linework','View','Base platform','Performance'" + t[b:])
    old = ("Imagery: Sentinel-2 L2A, 12 Aug and 14 Oct 2026, \u00a9 Copernicus. NDVI/NDWI 14 Oct "
           "computed from L2A reflectance (B03, B04, B08).<br>Imagery (Esri base): Esri World "
           "Imagery, \u00a9 Esri, Maxar, Earthstar Geographics, and the GIS User Community.<br>")
    need(old in t, "teks Data sources")
    t = t.replace(old, "Imagery: Sentinel-2 L2A, 14 Oct 2026 (the east strip is filled from 12 Aug), "
                  "\u00a9 Copernicus. NDVI 14 Oct computed from L2A reflectance (B04, B08); "
                  "NDMI from B08 and B11.<br>")
    old2 = "Sentinel-2 \u00a9 Copernicus \u00b7 Esri, Maxar, Earthstar Geographics \u00b7 ESA WorldCover"
    need(old2 in t, "teks atribusi")
    t = t.replace(old2, "Sentinel-2 \u00a9 Copernicus \u00b7 ESA WorldCover")

    with open(dst, "w", encoding="utf-8", newline="") as f:
        f.write(t)
    print("Selesai: %.1f MB -> %.1f MB" % (n0 / 1e6, len(t.encode("utf-8")) / 1e6))
    print("Hasil  :", dst)
    print("v9 tidak diubah.")


if __name__ == "__main__":
    main()
