#include <algorithm>

#include <vector>
#include <array>
#include <fstream>
#include <cstdint>
#include <iostream>
#include <iterator>
int main(int argc,char**argv){
 if(argc!=4)return 1;
 std::ifstream in(argv[1],std::ios::binary);
 std::vector<unsigned char>a((std::istreambuf_iterator<char>(in)),{});
 int m=std::stoi(argv[3]);std::vector<unsigned char>o(16,0);o[0]='d';o[1]='a';o[2]='t';o[12]=m;
 auto put=[&](int i,uint32_t v){for(int k=0;k<4;k++)o[i+k]=(v>>(8*k))&255;};
 std::array<int,65536>head;head.fill(-1);std::vector<int>prev(a.size(),-1);
 auto key=[&](int i){return ((a[i]*251+a[i+1])*251+a[i+2])&65535;};
 auto add=[&](int i){if(i+2<(int)a.size()){int k=key(i);prev[i]=head[k];head[k]=i;}};
 for(int i=0;i<(int)a.size();){
 int best=0,dist=0;
 if(i+2<(int)a.size()){
 int p=head[key(i)];
 while(p>=0&&i-p<=254){int d=i-p,l=0,lim=std::min({d,255,(int)a.size()-i});while(l<lim&&a[p+l]==a[i+l])l++;
 if(l>best){best=l;dist=d;}p=prev[p];}}
 if(best>=4){o.push_back(m);o.push_back(dist>=m?dist+1:dist);o.push_back(best);for(int j=0;j<best;j++)add(i+j);i+=best;}
 else{unsigned char c=a[i];o.push_back(c);if(c==m)o.push_back(c);add(i);i++;}}
 put(4,a.size());put(8,o.size()-4);
 std::ofstream f(argv[2],std::ios::binary);f.write((const char*)o.data(),o.size());
}
