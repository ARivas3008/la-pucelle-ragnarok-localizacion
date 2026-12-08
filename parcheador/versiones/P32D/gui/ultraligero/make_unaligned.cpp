// LPCOPY03 exact byte-granular delta generator. No game-specific payload.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
using namespace std;
using U=uint64_t;
struct File {
 int fd; size_t n; const unsigned char *p;
 File(const char *name){fd=open(name,O_RDONLY);if(fd<0)throw runtime_error("open");struct stat st{};if(fstat(fd,&st)||st.st_size<1||U(st.st_size)>=UINT32_MAX)throw runtime_error("size");n=st.st_size;p=(const unsigned char*)mmap(nullptr,n,PROT_READ,MAP_PRIVATE,fd,0);if(p==MAP_FAILED)throw runtime_error("mmap");}
 ~File(){munmap((void*)p,n);close(fd);}
};
static U load(const unsigned char*p){U v;memcpy(&v,p,8);return v;}
static U mix(U x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;x^=x>>31;return x;}
static U key(const unsigned char*p){return mix(load(p)^mix(load(p+8)));}
struct Index {
 struct Slot{U k;uint32_t off;};
 vector<Slot> v; size_t mask;
 Index(const File &a,size_t step){size_t n=1;while(n<(a.n/step+1)*2)n*=2;v.resize(n);mask=n-1;
 for(size_t i=0;i+16<=a.n;i+=step){U k=key(a.p+i);size_t h=k&mask;while(v[h].off&&v[h].k!=k)h=(h+1)&mask;if(!v[h].off)v[h]={k,uint32_t(i+1)};}
 }
 size_t get(U k)const{size_t h=k&mask;while(v[h].off&&v[h].k!=k)h=(h+1)&mask;return v[h].off?size_t(v[h].off-1):SIZE_MAX;}
};
static size_t prefix(const unsigned char*a,const unsigned char*b,size_t n){
 size_t i=0;
 while(i+64<=n&&!memcmp(a+i,b+i,64))i+=64;
 while(i+8<=n&&load(a+i)==load(b+i))i+=8;
 while(i<n&&a[i]==b[i])++i;return i;
}
static void put64(ofstream &f,U n){for(int i=0;i<8;i++){f.put(char(n&255));n>>=8;}}
int main(int argc,char**argv){
 if(argc!=5)return 2;
 File a(argv[1]),b(argv[2]);size_t step=stoul(argv[4]);if(step<16)throw runtime_error("step");
 Index A(a,step),B(b,step);ofstream f(argv[3],ios::binary);if(!f)throw runtime_error("output");
 f.write("LPCOPY03",8);U counts[4]={};U ops[4]={};
 auto lit=[&](size_t p,size_t n){if(!n)return;f.put(2);put64(f,n);f.write((const char*)b.p+p,n);counts[2]+=n;ops[2]++;};
 auto cp=[&](int op,size_t off,size_t n){f.put(char(op));put64(f,off);put64(f,n);counts[op]+=n;ops[op]++;};
 size_t pos=0,pend=0;
 while(pos<b.n){
  size_t best=0,bo=0;int op=0;
  auto try_a=[&](size_t q){if(q>=a.n)return;size_t n=prefix(a.p+q,b.p+pos,min(a.n-q,b.n-pos));if(n>best){best=n;bo=q;op=1;}};
  auto try_b=[&](size_t q){if(q>=pos)return;size_t n=prefix(b.p+q,b.p+pos,min(pos-q,b.n-pos));if(n>best){best=n;bo=q;op=3;}};
  // Same-offset comparison is cheap and covers unchanged source runs.
  if(pos<a.n&&b.p[pos]==a.p[pos])try_a(pos);
  if(pos+16<=b.n){U k=key(b.p+pos);try_a(A.get(k));try_b(B.get(k));}
  if(best>=32){
   // Extend backwards into pending literals, preserving non-overlap for op 3.
   size_t back=0;const unsigned char *s=op==1?a.p:b.p;
   while(back<pos-pend&&back<bo&&(op!=3||back<pos-bo-best)&&s[bo-back-1]==b.p[pos-back-1])++back;
   if(op==3&&bo+best>pos-back)throw runtime_error("overlap");
   lit(pend,pos-pend-back);cp(op,bo-back,best+back);pos+=best;pend=pos;
  }else ++pos;
 }
 lit(pend,b.n-pend);f.put(0);f.close();
 if(!f||counts[1]+counts[2]+counts[3]!=b.n)throw runtime_error("write");
 cerr<<"{\"source\":"<<counts[1]<<",\"literal\":"<<counts[2]<<",\"output\":"<<counts[3]<<",\"ops\":"<<ops[1]+ops[2]+ops[3]<<"}\n";
}
