import os, glob
src = open("run.py", encoding="utf-8").read()
exec(src.split("res = {")[0])
from tasks import T
m = open("multi.py", encoding="utf-8").read()
exec(m[m.index("M = {}"):m.index("def module(name, fns")])
def mod_multi(name, fns, w=1, extra=""):
    return '#include "%s.h"\n%s' % (name, extra) + "".join("%s {\n %s\n}\n" % (f[0], f[w]) for f in fns)
NEW = {
 "perror": '#include <cstdio>\nvoid e_() { perror("x"); }\n',
 "vprintf": '#include <cstdio>\n#include <cstdarg>\nvoid v_(const char* f, ...) { va_list a; va_start(a, f); vprintf(f, a); va_end(a); }\n',
 "write": '#include <unistd.h>\nvoid w_() { if (write(1, "x", 1) < 0) return; }\n',
}
from check import check  # kengaytirilgan versiya
mods = [(n, lambda e, n=n, p=p, b=r: module(n, p, b, e)) for n,p,r,a,t in T]
mods += [(n, lambda e, n=n, f=v[1]: mod_multi(n, f, 1, e)) for n,v in M.items()]
correct = [(n, module(n,p,b)) for n,p,r,a,t in T for b in (r,a)] + [(n, mod_multi(n,v[1],w)) for n,v in M.items() for w in (1,2)]
for n,p,r,a,t in T:
    open(n+".h","w").write("#pragma once\n"+p+"\n")
for n,v in M.items():
    open(n+".h","w").write("#pragma once\n%s\n%s\n" % (v[0], "".join(f[0]+";\n" for f in v[1])))
def chk(n, code):
    open("c.cpp","w").write(code); p = check("c.cpp", n+".h"); assert "kompilyatsiya xatosi" not in p, "kompilyatsiya ishlamadi: " + n; return bool(p)
print("moduls", len(mods))
print("FP", sum(chk(n,c) for n,c in correct), "/", len(correct))
for d in ("cerr","ofstream","fputs","global","cout","printf","main","static_local","static_global"):
    print(d, sum(chk(n, f(STRUCT[d][0])) for n,f in mods))
for d,e in NEW.items():
    print(d, sum(chk(n, f(e)) for n,f in mods))
