import os, re, subprocess, sys, tempfile

def strip(code):
    """Izohlar va satr literallarini olib tashlaydi."""
    return re.sub(r'//[^\n]*|/\*.*?\*/|"(\\.|[^"\\\n])*"|\'(\\.|[^\'\\\n])+\'', " ", code, flags=re.S)

def check(cpp, header="array_utils.h"):
    code = open(cpp, encoding="utf-8", errors="replace").read()
    no_comments = re.sub(r'//[^\n]*|/\*.*?\*/', " ", code, flags=re.S)
    problems = []
    if not re.search(r'#\s*include\s*"%s"' % re.escape(header), no_comments):
        problems.append("o'z .h fayli ulanmagan")
    if re.search(r'\b(cin|cout|cerr|clog|ifstream|ofstream|fstream|printf|fprintf|scanf|fscanf|puts|fputs|gets|fgets|getline|putchar|getchar|fputc|fopen|fread|fwrite)\b', strip(code)):
        problems.append("modulda kiritish/chiqarish bor")
    with tempfile.TemporaryDirectory() as d:
        obj = os.path.join(d, "m.o")
        build = subprocess.run(["g++", "-c", "-I.", cpp, "-o", obj], capture_output=True)
        if build.returncode != 0:
            return problems + ["kompilyatsiya xatosi"]
        nm = subprocess.run(["nm", "-C", obj], capture_output=True, text=True, check=True).stdout
    for line in nm.splitlines():
        m = re.match(r'[0-9a-fA-F]*\s+([A-Za-z])\s+(.+)', line)
        if not m:
            continue
        kind, name = m.groups()
        if kind == "T" and name in ("main", "_main"):
            problems.append("modulda main bor")
        # o'zgaruvchan xotiradagi belgilar; kompilyatornikilari hisoblanmaydi
        if kind in "BbDdCGgSs" and not name.startswith((".", "_", "std::", "__")):
            problems.append("global/static o'zgaruvchi: " + name)
    return problems

if __name__ == "__main__":
    files = sys.argv[1:] or ["array_utils.cpp"]
    for f in files:
        p = check(f)
        print(f, "->", "; ".join(p) if p else "TOZA")
