import os
from check import check
open("m.h","w").write("int f(int);\n")
P = [  # (nom, kod, signal kutiladimi)
 ("underscore", "int _count = 0;\nint f(int x){return _count+=x;}", 1),
 ("inline_var", "inline int g = 0;\nint f(int x){return g+=x;}", 1),
 ("template_static", "template<class T> int h(){static int n=0; return ++n;}\nint f(int x){return h<int>()+x;}", 1),
 ("sstream_getline", "#include <sstream>\n#include <string>\nint f(int x){std::istringstream s(\"a b\"); std::string w; std::getline(s,w); return x;}", 0),
 ("var_named_puts", "int f(int x){int puts=x; return puts;}", 0),
 ("const_table", "static const int T[3]={1,2,3};\nint f(int x){return T[x%3];}", 0),
 ("inline_constexpr", "inline constexpr int N=5;\nint f(int x){const int* p=&N; return x+*p;}", 0),
 ("virtual_class", "struct A{virtual int v(){return 1;}};\nint f(int x){A a; A* p=&a; return p->v()+x;}", 0),
 ("unused_inline_cout", "#include <iostream>\ninline void s(){std::cout<<1;}\nint f(int x){return x;}", 1),
 ("printf_call", "#include <cstdio>\nint f(int x){printf(\"%d\",x); return x;}", 1),
 ("scanf_call", "#include <cstdio>\nint f(int x){scanf(\"%d\",&x); return x;}", 1),
 ("cout_call", "#include <iostream>\nint f(int x){std::cout<<x; return x;}", 1),
 ("write_call", "#include <unistd.h>\nint f(int x){write(1,\"a\",1); return x;}", 1),
 ("perror_call", "#include <cstdio>\nint f(int x){perror(\"e\"); return x;}", 1),
]
ok = 0
for n, code, want in P:
    open("p.cpp","w").write('#include "m.h"\n' + code + "\n")
    r = check("p.cpp", "m.h"); good = "kompilyatsiya xatosi" not in r and bool(r) == bool(want); ok += good
    print("OK " if good else "XATO", n, r)
print(ok, "/", len(P))
os.remove("p.cpp"); os.remove("m.h")
