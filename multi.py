import os, sys, subprocess, json, re, tempfile
from check_v1 import check
# run.py dagi funksiyalarni qayta ishlatamiz (tajriba qismisiz)
src = open("run.py", encoding="utf-8").read()
exec(src.split("res = {")[0])  # mutants, tests_src, STRUCT
ASAN = ["-fsanitize=address","-g"] if "asan" in sys.argv else []

M = {}  # nom: (sarlavha, [(prototip, etalon, muqobil)], testlar)
M["stack"] = ("struct Stack { int data[4]; int size; };", [
 ("void init(Stack& s)", "s.size = 0;", "s = Stack(); s.size = 0;"),
 ("bool push(Stack& s, int x)", "if (s.size >= 4) return false; s.data[s.size] = x; s.size++; return true;", "if (s.size < 4) { s.data[s.size++] = x; return true; } return false;"),
 ("bool pop(Stack& s, int& x)", "if (s.size == 0) return false; s.size--; x = s.data[s.size]; return true;", "if (s.size > 0) { x = s.data[--s.size]; return true; } return false;")],
 ["Stack s; s.size=9; init(s); assert(s.size==0);","Stack s; init(s); int x=0; assert(!pop(s,x));",
  "Stack s; init(s); assert(push(s,1)); assert(push(s,2)); int x=0; assert(pop(s,x)&&x==2); assert(pop(s,x)&&x==1); assert(!pop(s,x));",
  "Stack s; init(s); for(int i=0;i<4;i++) assert(push(s,i)); assert(!push(s,9)); assert(s.size==4);"])
M["matrix"] = ("", [
 ("int total(const int m[][3], int r)", "int s = 0; for (int i = 0; i < r; i++) for (int j = 0; j < 3; j++) s += m[i][j]; return s;", "int s = 0; const int* p = &m[0][0]; for (int k = 0; k < r * 3; k++) s += p[k]; return s;"),
 ("int rowMax(const int m[][3], int i)", "int b = m[i][0]; for (int j = 1; j < 3; j++) if (m[i][j] > b) b = m[i][j]; return b;", "int b = m[i][2]; for (int j = 0; j < 2; j++) if (m[i][j] > b) b = m[i][j]; return b;"),
 ("int diagSum(const int m[][3])", "int s = 0; for (int i = 0; i < 3; i++) s += m[i][i]; return s;", "return m[0][0] + m[1][1] + m[2][2];")],
 ["int m[2][3]={{1,2,3},{4,5,6}}; assert(total(m,2)==21); assert(total(m,0)==0);",
  "int m[2][3]={{-9,-2,-5},{7,1,2}}; assert(rowMax(m,0)==-2); assert(rowMax(m,1)==7);",
  "int m[2][3]={{1,2,3},{4,5,9}}; assert(rowMax(m,0)==3); assert(rowMax(m,1)==9);",
  "int m[3][3]={{1,2,3},{4,5,6},{7,8,10}}; assert(diagSum(m)==16);"])
M["strutil"] = ("", [
 ("int length(const char* s)", "int n = 0; while (s[n] != '\\0') n++; return n;", "const char* p = s; while (*p) p++; return p - s;"),
 ("void upper(char* s)", "for (int i = 0; s[i] != '\\0'; i++) if (s[i] >= 'a' && s[i] <= 'z') s[i] = s[i] - 'a' + 'A';", "for (; *s; s++) if (*s >= 'a' && *s <= 'z') *s -= 32;"),
 ("int countChar(const char* s, char c)", "int k = 0; for (int i = 0; s[i] != '\\0'; i++) if (s[i] == c) k++; return k;", "int k = 0; while (*s) k += (*s++ == c); return k;")],
 ['assert(length("")==0); assert(length("abc")==3);','char s[]="azAZ1{`"; upper(s); assert(s[0]==\'A\'&&s[1]==\'Z\'&&s[2]==\'A\'&&s[3]==\'Z\'&&s[4]==\'1\'&&s[5]==\'{\'&&s[6]==\'`\');',
  'assert(countChar("banana",\'a\')==3); assert(countChar("",\'a\')==0); assert(countChar("ab",\'b\')==1);'])
M["stats"] = ("", [
 ("int minOf(const int a[], int n)", "int m = a[0]; for (int i = 1; i < n; i++) if (a[i] < m) m = a[i]; return m;", "int m = a[n-1]; for (int i = 0; i < n - 1; i++) if (a[i] < m) m = a[i]; return m;"),
 ("int rangeOf(const int a[], int n)", "int lo = minOf(a, n); int hi = a[0]; for (int i = 1; i < n; i++) if (a[i] > hi) hi = a[i]; return hi - lo;", "int hi = a[0]; for (int i = 0; i < n; i++) if (a[i] > hi) hi = a[i]; return hi - minOf(a, n);"),
 ("double mean(const int a[], int n)", "double s = 0; for (int i = 0; i < n; i++) s += a[i]; return s / n;", "int s = 0; for (int i = 0; i < n; i++) s += a[i]; return 1.0 * s / n;")],
 ["int a[]={5,-2,9}; assert(minOf(a,3)==-2);","int a[]={3,4,1}; assert(minOf(a,3)==1);","int a[]={5,-2,9}; assert(rangeOf(a,3)==11);","int a[]={9,4}; assert(rangeOf(a,2)==5);","int a[]={1,2}; assert(mean(a,2)==1.5);","int a[]={7}; assert(mean(a,1)==7.0);"])

def module(name, fns, which=1, extra="", replace=None):
    out = '#include "%s.h"\n%s' % (name, extra)
    for k, f in enumerate(fns):
        out += "%s {\n    %s\n}\n" % (f[0], replace[1] if replace and replace[0]==k else f[which])
    return out
def test(name, code):
    open("m.cpp","w").write(code)
    if subprocess.run(["g++",*ASAN,"-I.","t_%s.cpp"%name,"m.cpp","-o","t.exe"],capture_output=True).returncode: return "compile"
    try: r = subprocess.run([os.path.abspath("t.exe")],capture_output=True,timeout=2)
    except subprocess.TimeoutExpired: return "killed"
    return "pass" if r.returncode==0 else "killed"

out = {"mods":{}, "struct":{}, "fp":0, "correct":0, "tests":0}
for name,(decl,fns,tests) in M.items():
    open(name+".h","w").write("#pragma once\n%s\n%s\n" % (decl, "".join(f[0]+";\n" for f in fns)))
    open("t_%s.cpp"%name,"w").write(tests_src(name,tests)); out["tests"] += len(tests)
    for w in (1,2):
        code = module(name,fns,w); r = test(name,code); assert r=="pass", (name,w,r)
        open("c.cpp","w").write(code); out["correct"]+=1; out["fp"] += bool(check("c.cpp",name+".h"))
    total=killed=comp=0
    for k,f in enumerate(fns):
        for a,b,body in mutants(f[1]):
            o = test(name, module(name,fns,1,replace=(k,body)))
            if o=="compile": comp+=1; continue
            total+=1; killed += o=="killed"
            if o!="killed": print("SURV",name,f[0].split("(")[0],a,b,"|",body)
    out["mods"][name]=[total,killed,comp]
    if not ASAN:
        for d,(extra,noinc) in STRUCT.items():
            code = module(name,fns,1,extra)
            if noinc: code = code.replace('#include "%s.h"\n'%name,"")
            open("c.cpp","w").write(code)
            v = out["struct"].setdefault(d,[0,0]); v[0]+=bool(check("c.cpp",name+".h")); v[1]+= test(name,code)!="pass"
print(json.dumps(out))
