import os, re, subprocess, sys, tempfile

CXX = os.environ.get("CXX", "g++")
NM = os.environ.get("NM", "nm")

def strip(code):
    """Izohlar va satr literallarini olib tashlaydi."""
    return re.sub(r'//[^\n]*|/\*.*?\*/|"(\\.|[^"\\\n])*"|\'(\\.|[^\'\\\n])+\'', " ", code, flags=re.S)

SKIP = (".", "std::", "__", "_GLOBAL_", "DW.ref", "vtable for", "VTT for",
        "typeinfo ", "guard variable for")
C_IO = {"printf", "fprintf", "vprintf", "vfprintf", "scanf", "fscanf", "puts", "fputs",
        "vscanf", "vfscanf", "putchar", "getchar", "putc", "getc", "fputc", "fgetc", "gets", "fgets", "fopen",
        "freopen", "fread", "fwrite", "perror", "read", "write", "open"}

def is_io(name):
    if re.match(r'std::w?(cin|cout|cerr|clog)$', name):
        return True
    if re.match(r'(\S+ )?std::(__cxx11::)?basic_(ifstream|ofstream|fstream|filebuf)\b', name):
        return True
    n = re.sub(r'^(__imp_|__mingw_|__isoc99_|__isoc23_)+', "", name)
    n = re.sub(r'^__(\w+)_chk$', r'\1', n)
    return n in C_IO

def check(cpp, header="array_utils.h"):
    code = open(cpp, encoding="utf-8", errors="replace").read()
    no_comments = re.sub(r'//[^\n]*|/\*.*?\*/', " ", code, flags=re.S)
    problems = []
    if not re.search(r'#\s*include\s*"%s"' % re.escape(header), no_comments):
        problems.append("o'z .h fayli ulanmagan")
    with tempfile.TemporaryDirectory() as d:
        obj = os.path.join(d, "m.o")
        build = subprocess.run([CXX, "-std=c++17", "-fkeep-inline-functions", "-c", "-I.", cpp, "-o", obj], capture_output=True)
        if build.returncode != 0:
            return problems + ["kompilyatsiya xatosi"]
        nm = subprocess.run([NM, "-C", obj], capture_output=True, text=True, check=True).stdout
        # ELF: faqat o'qiladigan bo'limdagi belgilar o'zgaruvchi emas
        sysv = subprocess.run([NM, "-C", "-f", "sysv", obj], capture_output=True, text=True).stdout
        readonly = {p[0].strip() for p in (l.split("|") for l in sysv.splitlines())
                    if len(p) == 7 and p[6].strip().startswith((".rodata", ".data.rel.ro"))}
    io = False
    for line in nm.splitlines():
        m = re.match(r'[0-9a-fA-F]*\s+([A-Za-z])\s+(.+)', line)
        if not m:
            continue
        kind, name = m.groups()
        if kind == "T" and name in ("main", "_main"):
            problems.append("modulda main bor")
        # tashqaridan olinadigan (aniqlanmagan) kiritish/chiqarish belgilari
        if kind == "U" and is_io(name):
            io = True
        # yoziladigan ma'lumotlar; kompilyator belgilari hisoblanmaydi
        if kind in "BbDdCGgSsuVv" and not name.startswith(SKIP) and name not in readonly:
            problems.append("global/static o'zgaruvchi: " + name)
    if io:
        problems.append("modulda kiritish/chiqarish bor")
    return problems

if __name__ == "__main__":
    files = sys.argv[1:] or ["array_utils.cpp"]
    for f in files:
        p = check(f)
        print(f, "->", "; ".join(p) if p else "TOZA")
