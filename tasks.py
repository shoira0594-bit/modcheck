# Har topshiriq: (nom, prototip, etalon tana, muqobil tana, testlar ifodalari)
T = []
def t(name, proto, ref, alt, tests): T.append((name, proto, ref, alt, tests))

t("maxof","int maxOf(const int a[], int n);",
"int m = a[0]; for (int i = 1; i < n; i++) if (a[i] > m) m = a[i]; return m;",
"int m = a[n-1]; int i = n - 2; while (i >= 0) { if (m < a[i]) m = a[i]; i--; } return m;",
["int a[]={-5,-2,-9}; assert(maxOf(a,3)==-2);","int a[]={1,2,7}; assert(maxOf(a,3)==7);","int a[]={8,3,4}; assert(maxOf(a,3)==8);","int a[]={4}; assert(maxOf(a,1)==4);"])
t("sumof","int sumOf(const int a[], int n);",
"int s = 0; for (int i = 0; i < n; i++) s += a[i]; return s;",
"if (n == 0) return 0; return a[n-1] + sumOf(a, n-1);",
["int a[]={8,3,4}; assert(sumOf(a,3)==15);","int a[]={8}; assert(sumOf(a,0)==0);","int a[]={-1,1,-5}; assert(sumOf(a,3)==-5);"])
t("counteven","int countEven(const int a[], int n);",
"int c = 0; for (int i = 0; i < n; i++) if (a[i] % 2 == 0) c++; return c;",
"int c = n; for (int i = 0; i < n; i++) if (a[i] % 2 != 0) c--; return c;",
["int a[]={8,3,4}; assert(countEven(a,3)==2);","int a[]={-5,-2,-9}; assert(countEven(a,3)==1);","int a[]={1,2,7}; assert(countEven(a,2)==1);","int a[]={2}; assert(countEven(a,0)==0);"])
t("indexof","int indexOf(const int a[], int n, int key);",
"for (int i = 0; i < n; i++) if (a[i] == key) return i; return -1;",
"int r = -1; for (int i = n-1; i >= 0; i--) if (a[i] == key) r = i; return r;",
["int a[]={5,6,7}; assert(indexOf(a,3,5)==0);","int a[]={5,6,7}; assert(indexOf(a,3,7)==2);","int a[]={5,6,7}; assert(indexOf(a,3,9)==-1);","int a[]={4,4}; assert(indexOf(a,2,4)==0);","int a[]={5,6,7}; assert(indexOf(a,2,7)==-1);"])
t("reverse","void reverseArr(int a[], int n);",
"for (int i = 0; i < n / 2; i++) { int x = a[i]; a[i] = a[n-1-i]; a[n-1-i] = x; }",
"int l = 0, r = n - 1; while (l < r) { int x = a[l]; a[l] = a[r]; a[r] = x; l++; r--; }",
["int a[]={1,2,3}; reverseArr(a,3); assert(a[0]==3&&a[1]==2&&a[2]==1);","int a[]={1,2,3,4}; reverseArr(a,4); assert(a[0]==4&&a[1]==3&&a[2]==2&&a[3]==1);","int a[]={9,8}; reverseArr(a,1); assert(a[0]==9&&a[1]==8);"])
t("issorted","bool isSorted(const int a[], int n);",
"for (int i = 1; i < n; i++) if (a[i-1] > a[i]) return false; return true;",
"int i = 0; while (i + 1 < n && a[i] <= a[i+1]) i++; return i + 1 >= n;",
["int a[]={1,2,3}; assert(isSorted(a,3));","int a[]={1,3,2}; assert(!isSorted(a,3));","int a[]={2,1,3}; assert(!isSorted(a,3));","int a[]={2,2}; assert(isSorted(a,2));","int a[]={5}; assert(isSorted(a,0));"])
t("gcd","int gcd(int a, int b);",
"while (b != 0) { int r = a % b; a = b; b = r; } return a;",
"return b == 0 ? a : gcd(b, a % b);",
["assert(gcd(12,18)==6);","assert(gcd(18,12)==6);","assert(gcd(7,13)==1);","assert(gcd(5,0)==5);","assert(gcd(0,5)==5);"])
t("isprime","bool isPrime(int n);",
"if (n < 2) return false; for (int d = 2; d * d <= n; d++) if (n % d == 0) return false; return true;",
"int c = 0; for (int d = 1; d <= n; d++) if (n % d == 0) c++; return c == 2;",
["assert(!isPrime(0));","assert(!isPrime(1));","assert(isPrime(2));","assert(isPrime(3));","assert(!isPrime(4));","assert(!isPrime(9));","assert(isPrime(13));","assert(!isPrime(25));"])
t("factorial","long long factorial(int n);",
"long long r = 1; for (int i = 2; i <= n; i++) r *= i; return r;",
"return n <= 1 ? 1 : n * factorial(n - 1);",
["assert(factorial(0)==1);","assert(factorial(1)==1);","assert(factorial(2)==2);","assert(factorial(5)==120);"])
t("digitsum","int digitSum(int n);",
"int s = 0; while (n > 0) { s += n % 10; n /= 10; } return s;",
"return n == 0 ? 0 : n % 10 + digitSum(n / 10);",
["assert(digitSum(0)==0);","assert(digitSum(7)==7);","assert(digitSum(1234)==10);","assert(digitSum(100)==1);"])
t("vowels","int countVowels(const char* s);",
"int c = 0; for (int i = 0; s[i] != '\\0'; i++) { char x = s[i]; if (x=='a'||x=='e'||x=='i'||x=='o'||x=='u') c++; } return c;",
"int c = 0; while (*s) { switch (*s++) { case 'a': case 'e': case 'i': case 'o': case 'u': c++; } } return c;",
['assert(countVowels("")==0);','assert(countVowels("aeiou")==5);','assert(countVowels("xyz")==0);','assert(countVowels("banana")==3);'])
t("palindrome","bool isPalindrome(const char* s);",
"int n = 0; while (s[n] != '\\0') n++; for (int i = 0; i < n / 2; i++) if (s[i] != s[n-1-i]) return false; return true;",
"const char* e = s; while (*e) e++; if (e == s) return true; e--; while (s < e) if (*s++ != *e--) return false; return true;",
['assert(isPalindrome(""));','assert(isPalindrome("a"));','assert(isPalindrome("abba"));','assert(isPalindrome("aba"));','assert(!isPalindrome("ab"));','assert(!isPalindrome("abca"));'])
