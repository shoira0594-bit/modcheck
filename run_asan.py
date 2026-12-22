import os, re, subprocess, tempfile, time, json
from tasks import T
from check_v1 import check

def module(name, proto, body, extra=""):
    return '#include "%s.h"\n%s%s {\n    %s\n}\n' % (name, extra, proto.rstrip(";"), body)

def tests_src(name, tests):
    return '#include <cassert>\n#include "%s.h"\nint main() {\n%s\n return 0; }\n' % (name, "\n".join("{%s}" % x for x in tests))

def run_tests(name, code):
    open("m.cpp","w").write(code)
    b = subprocess.run(["g++","-fsanitize=address","-g","-I.","t_%s.cpp"%name,"m.cpp","-o","t.exe"], capture_output=True)
    if b.returncode: return "compile"
    try: r = subprocess.run([os.path.abspath("t.exe")], capture_output=True, timeout=2)
    except subprocess.TimeoutExpired: return "killed"
    return "pass" if r.returncode == 0 else "killed"

OPS = {"<=":["<",">"], ">=":[">","<"], "==":["!="], "!=":["=="], "&&":["||"], "||":["&&"],
       "+=":["-="], "-=":["+="], "*=":["+="], "/=":["*="], "++":["--"], "--":["++"],
       "<":["<=",">="], ">":[">=","<="], "+":["-"], "-":["+"], "*":["+"], "/":["*"], "%":["/"]}
TOK = re.compile(r"'(?:\\.|[^'\\])*'|<=|>=|==|!=|&&|\|\||\+=|-=|\*=|/=|%=|\+\+|--|\w+|\S|\s+")

def mutants(body):
    toks = TOK.findall(body)
    for i, k in enumerate(toks):
        prev = next((x for x in reversed(toks[:i]) if not x.isspace()), "")
        reps = []
        if k in OPS:
            binary = re.match(r"[\w\)\]']", prev) and prev not in ("return", "char", "int")
            if k in ("*", "-", "+") and not binary: continue
            reps = OPS[k]
        elif k.isdigit():
            reps = [str(int(k)+1)] + ([str(int(k)-1)] if int(k) > 0 else [])
        for r in reps:
            yield k, r, "".join(toks[:i] + [r] + toks[i+1:])

STRUCT = {  # nuqson: (modul boshiga qo'shimcha, include olib tashlansinmi)
 "global": ("int g_state;\n", False),
 "static_global": ("static int calls = 0;\nint bump_() { return ++calls; }\n", False),
 "static_local": ("int nextId_() { static int id = 0; return ++id; }\n", False),
 "cout": ("#include <iostream>\nvoid show_(int x) { std::cout << x; }\n", False),
 "printf": ('#include <cstdio>\nvoid show_(int x) { printf("%d", x); }\n', False),
 "main": ("int main() { return 0; }\n", False),
 "no_include": ("", True),
 "cerr": ("#include <iostream>\nvoid warn_(int x) { std::cerr << x; }\n", False),
 "ofstream": ('#include <fstream>\nvoid save_(int x) { std::ofstream f("log.txt"); f << x; }\n', False),
 "fputs": ('#include <cstdio>\nvoid say_() { fputs("hi", stdout); }\n', False),
}

res = {"tasks":{}, "struct":{k:{"check":0,"tests":0} for k in STRUCT}, "fp":0, "correct":0, "ops":{}}
times = []; survivors = []
for name, proto, ref, alt, tests in T:
    open(name+".h","w").write("#pragma once\n"+proto+"\n")
    open("t_%s.cpp"%name,"w").write(tests_src(name, tests))
    for body in (ref, alt):
        code = module(name, proto, body)
        assert run_tests(name, code) == "pass", name
        open("c.cpp","w").write(code)
        s = time.perf_counter(); p = check("c.cpp", name+".h"); times.append(time.perf_counter()-s)
        res["correct"] += 1
        if p: res["fp"] += 1; print("FP", name, p)
    total = killed = comp = 0
    for k, r, mbody in mutants(ref):
        o = run_tests(name, module(name, proto, mbody))
        if o == "compile": comp += 1; continue
        cls = "constant" if k.isdigit() else "relational" if k in ("<","<=",">",">=","==","!=") else "logical" if k in ("&&","||") else "arithmetic/update"
        c = res["ops"].setdefault(cls, [0,0]); c[1]+=1; total+=1
        if o == "killed": killed+=1; c[0]+=1
        else: survivors.append((name, k, r, mbody))
    res["tasks"][name] = [total, killed, comp]
    for d, (extra, noinc) in STRUCT.items():
        code = module(name, proto, ref, extra)
        if noinc: code = code.replace('#include "%s.h"\n'%name, "")
        open("c.cpp","w").write(code)
        res["struct"][d]["check"] += bool(check("c.cpp", name+".h"))
        res["struct"][d]["tests"] += run_tests(name, code) != "pass"
res["ms"] = 1000*sum(times)/len(times)
print(json.dumps(res, indent=1))
for s in survivors: print("SURV", s)
