// Prefix-adder designer: 33 columns (column 0 = carry-in, column i+1 = bit i).
// A design is the set of groups (m,l) that exist. It is mapped to sky130 gates, sized greedily against liberty tables
// at the slow corner, and improved by simulated annealing: fewest MOSFETs that still meet a delay target.
#include <bits/stdc++.h>
using namespace std;
#ifndef BW
#define BW 32
#endif
const int N=BW+1; typedef unsigned __int128 u128; static int pop(u128 x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));} typedef vector<u128> G; // row m: bitmask of l
struct Tab{float x[7],y[7],v[49]; int ix(const float*a,float p)const{int i=0;while(i<5&&a[i+1]<p)i++;return i;}
 float at(float s,float c)const{int i=ix(x,s),j=ix(y,c);float u=(s-x[i])/(x[i+1]-x[i]),w=(c-y[j])/(y[j+1]-y[j]);const float*p=v+i*7+j;return (p[0]*(1-u)+p[7]*u)*(1-w)+(p[1]*(1-u)+p[8]*u)*w;}};
struct Arc{int pin,sn;Tab t[4];}; struct Cell{string f;int s,mos,np;float area,cap[4];vector<Arc> a;};
vector<vector<Cell>> F; map<string,int> FI;
void load(const char*fn){ifstream in(fn);string f;while(in>>f){Cell c;c.f=f;int na;in>>c.s>>c.mos>>c.area>>c.np;for(int i=0;i<c.np;i++)in>>c.cap[i];in>>na;c.a.resize(na);
 for(auto&a:c.a){in>>a.pin>>a.sn;for(auto&t:a.t){for(auto&q:t.x)in>>q;for(auto&q:t.y)in>>q;for(auto&q:t.v)in>>q;}}
 if(!FI.count(f)){FI[f]=F.size();F.push_back({});}F[FI[f]].push_back(c);}}
struct Inst{int f,s,in[4],out;}; 
struct NL{vector<Inst> I;int nn=0;vector<int> drv;vector<string> name;vector<int> outs;vector<int> kind;
 int net(){drv.push_back(-1);name.push_back("");return nn++;}
 int add(int f,initializer_list<int> in,int s=0){Inst x;x.f=f;x.s=s;int k=0;for(int q:in)x.in[k++]=q;x.out=net();drv[x.out]=I.size();I.push_back(x);return x.out;}};
int INV,BUF,NAND,NOR,AOI,OAI,NOR2B,NAND2B,XOR,XNOR,AO,OA,AND,OR,MAJ,DFF,AOIB,OAIB;
struct Opt{bool share=1;bool prune=1;} O;
struct Des{G g,flip,iso;}; // flip: use non-inverting merge gate
// legalise: every group's lower half must exist
bool legal(G&g){bool ch=0;for(int m=0;m<N;m++){u128 w=g[m]|(u128(1)<<m)|1;if(w!=g[m])g[m]=w,ch=1;}
 for(int m=N-1;m>0;m--){int k=m;for(int l=m-1;l>=0;l--)if(g[m]>>l&1){if(!(g[k-1]>>l&1))g[k-1]|=u128(1)<<l,ch=1;k=l;}}return ch;}
void build(const Des&d,NL&n){n=NL();vector<int> a(N),b(N);for(int i=1;i<N;i++){int q=n.net();n.name[q]="a["+to_string(i-1)+"]";a[i]=n.add(DFF,{q});q=n.net();n.name[q]="b["+to_string(i-1)+"]";b[i]=n.add(DFF,{q});}
 int q=n.net();n.name[q]="cin";int cin=n.add(DFF,{q});
 vector<array<pair<int,int>,N>> Gs(N),Ps(N);vector<int> inv(20000,-1);vector<char> isn(20000,0);
 auto pol=[&](pair<int,int> s,int w){if(s.second==w&&!isn[s.first])return s.first;if(s.second==w){int&v=inv[s.first];if(v<0)v=n.add(INV,{s.first});if(inv[v]<0)inv[v]=n.add(INV,{v});return inv[v];}int&v=inv[s.first];if(v<0)v=n.add(INV,{s.first});if(!isn[s.first]&&inv[v]<0)inv[v]=s.first;return v;};
 // which propagates are needed
 vector<u128> needP(N,0);
 for(int m=N-1;m>0;m--){int k=m;vector<array<int,2>> st;for(int l=m-1;l>=0;l--)if(d.g[m]>>l&1){st.push_back({k,l});k=l;}
   for(int z=(int)st.size()-1;z>=0;z--){int kk=st[z][0],l=st[z][1];needP[m]|=u128(1)<<kk; if(l>0&&(needP[m]>>l&1))needP[kk-1]|=u128(1)<<l;}}
 Gs[0][0]={cin,0};vector<pair<int,int>> p0(N);
 for(int i=1;i<N;i++){int g=n.add(NAND,{a[i],b[i]});bool xb=d.flip[i]>>i&1;int p=xb?n.add(OAI,{a[i],b[i],g}):n.add(NOR,{a[i],b[i]});Gs[i][i]={g,1};Ps[i][i]={p,1};if(xb){p0[i]={p,1};continue;}
   p0[i]=O.share?make_pair(n.add(NAND2B,{p,g}),1):make_pair(n.add(XOR,{a[i],b[i]}),0);}
 // rows depend only on lower rows
 for(int m=1;m<N;m++){int k=m;for(int l=m-1;l>=0;l--)if(d.g[m]>>l&1){auto gh=Gs[m][k];int w=gh.second;int gl=pol(Gs[k-1][l],w),ph=pol(Ps[m][k],w);bool fl=d.flip[m]>>l&1;
    Gs[m][l]={n.add(fl?(w?OA:AO):(w?OAI:AOI),{ph,gl,gh.first}),fl?w:!w};if(d.iso[m]>>l&1)isn[Gs[m][l].first]=1;
    if(l>0&&(needP[m]>>l&1)){int pl=pol(Ps[k-1][l],w);Ps[m][l]={n.add(fl?(w?OR:AND):(w?NOR:NAND),{ph,pl}),fl?w:!w};}
    k=l;}}
 for(int i=1;i<N;i++){auto c=Gs[i-1][0];if(isn[c.first])c={pol(c,!c.second),!c.second};bool inverted=c.second^p0[i].second;int s=n.add(inverted?XNOR:XOR,{p0[i].first,c.first});n.name[s]="sum["+to_string(i-1)+"]";n.outs.push_back(s);}
 auto c=Gs[N-1][0];int s;if(c.second)s=n.add(INV,{c.first},1);else s=n.add(BUF,{c.first},1);n.name[s]="cout";n.outs.push_back(s);}
struct STA{vector<float> cap,at[2],sl[2],fo;vector<int> from[2];vector<int> fe[2];};
float W0=2.2,W1=1.8;const float DLOAD=1.9;
void loads(const NL&n,STA&s){s.cap.assign(n.nn,0);s.fo.assign(n.nn,0);for(auto&x:n.I){auto&c=F[x.f][x.s];for(int k=0;k<c.np;k++){s.cap[x.in[k]]+=c.cap[k];s.fo[x.in[k]]++;}}
 for(int o:n.outs)s.cap[o]+=DLOAD,s.fo[o]++;for(int i=0;i<n.nn;i++)if(s.fo[i])s.cap[i]+=W0+W1*(s.fo[i]-1);}
int wo,we;
float sta(const NL&n,STA&s,size_t i0=0){if(!i0)for(int e:{0,1}){s.at[e].assign(n.nn,0);s.sl[e].assign(n.nn,0.09);s.from[e].assign(n.nn,-1);s.fe[e].assign(n.nn,0);}
 for(size_t i=i0;i<n.I.size();i++){auto&x=n.I[i];auto&c=F[x.f][x.s];float L=s.cap[x.out];float A[2]={-1,-1},S[2]={0,0};
  for(auto&a:c.a){int q=x.in[a.pin];for(int e:{0,1}){int lo=a.sn==0?0:(a.sn>0?e:!e),hi=a.sn==0?1:lo;if(x.f==DFF)lo=hi=0;for(int ie=lo;ie<=hi;ie++){float sl=s.sl[ie][q];float d=s.at[ie][q]+a.t[e].at(sl,L),t=a.t[2+e].at(sl,L);
    if(d>A[e]){A[e]=d;s.from[e][x.out]=a.pin;s.fe[e][x.out]=ie;}S[e]=max(S[e],t);}}}
  for(int e:{0,1})s.at[e][x.out]=A[e],s.sl[e][x.out]=S[e];}
 float w=0;for(int o:n.outs)for(int e:{0,1}){float v=s.at[e][o]+0.12f*s.sl[e][o];if(v>w)w=v,wo=o,we=e;}return w;}
int mos(const NL&n){int t=0;for(auto&x:n.I)if(x.f!=DFF)t+=F[x.f][x.s].mos;return t;}
float area(const NL&n){float t=0;for(auto&x:n.I)if(x.f!=DFF)t+=F[x.f][x.s].area;return t;}
// greedy sizing: upsize the path gate with the best (estimated) gain per MOSFET until the target is met
float size(NL&n,float T,int maxit,STA&s){loads(n,s);float D=sta(n,s);vector<char> ban(n.I.size(),0);vector<int> bs(n.I.size());float bestD=D;for(size_t i=0;i<n.I.size();i++)bs[i]=n.I[i].s;int fail=0;
 for(int it=0;it<maxit&&D>T;it++){int o=wo,e=we,best=-1;float bg=0;
  while(n.drv[o]>=0){int i=n.drv[o];auto&x=n.I[i];if(x.f==DFF)break;int pin=s.from[e][o],ie=s.fe[e][o],q=x.in[pin];
   if(!ban[i]&&x.s+1<(int)F[x.f].size()){auto&c=F[x.f][x.s],&c2=F[x.f][x.s+1];float L=s.cap[o];
     auto dl=[&](const Cell&c){float b=0;for(auto&a:c.a)if(a.pin==pin&&(a.sn==0||(a.sn>0)==(e==ie)))b=max(b,a.t[e].at(s.sl[ie][q],L)+0.25f*a.t[2+e].at(s.sl[ie][q],L));return b;};
     float g=dl(c)-dl(c2);int j=n.drv[q];if(j>=0){auto&y=n.I[j];auto&cy=F[y.f][y.s];int p2=s.from[ie][q],ie2=s.fe[ie][q];float dc=c2.cap[pin]-c.cap[pin];if(p2>=0)for(auto&a:cy.a)if(a.pin==p2){float z=s.sl[ie2][y.in[p2]];g-=a.t[ie].at(z,s.cap[q]+dc)-a.t[ie].at(z,s.cap[q])+0.25f*(a.t[2+ie].at(z,s.cap[q]+dc)-a.t[2+ie].at(z,s.cap[q]));break;}}
     g/=(c2.mos-c.mos)+0.5f;if(g>bg)bg=g,best=i;}
   o=q;e=ie;}
  if(best<0)break;auto&x=n.I[best];auto&c=F[x.f][x.s],&c2=F[x.f][x.s+1];for(int k=0;k<c.np;k++)s.cap[x.in[k]]+=c2.cap[k]-c.cap[k];x.s++;int i0=best;for(int k=0;k<c.np;k++)i0=min(i0,max(0,n.drv[x.in[k]]));
  float D2=sta(n,s,i0);if(D2>D+1e-4){for(int k=0;k<c.np;k++)s.cap[x.in[k]]-=c2.cap[k]-c.cap[k];x.s--;ban[best]=1;D=sta(n,s,i0);}else D=D2;}
 return D;}
void recover(NL&n,float T,STA&s){loads(n,s);bool ch=1;while(ch){ch=0;for(auto&x:n.I)if(x.f!=DFF&&x.s>0){x.s--;loads(n,s);if(sta(n,s)<=T)ch=1;else x.s++;}}loads(n,s);sta(n,s);}
G classic(string k){G g(N,0);auto R=[&](int i,int l){if(i>=0)g[i+1]|=u128(1)<<max(0,l+1);}; // bits; l=-1 = carry-in
 // follow the textbook graphs; carry-in merges into bit 0 first, as in the earlier study
 vector<map<int,int>> L;int n=N-1;
 if(k=="ks")for(int d=1;d<n;d*=2){map<int,int>m;for(int i=d;i<n;i++)m[i]=i-d;L.push_back(m);}
 if(k=="sk")for(int d=1;d<n;d*=2){map<int,int>m;for(int i=0;i<n;i++)if(i&d)m[i]=i/d*d-1;L.push_back(m);}
 if(k=="bk"){for(int d=1;d<n;d*=2){map<int,int>m;for(int i=0;i<n;i++)if(i%(2*d)==2*d-1)m[i]=i-d;L.push_back(m);}for(int d=n/4;d>=1;d/=2){map<int,int>m;for(int i=2*d;i<n;i++)if(i%(2*d)==d-1)m[i]=i-d;L.push_back(m);}}
 if(k=="hc"){map<int,int>m;for(int i=1;i<n;i+=2)m[i]=i-1;L.push_back(m);for(int d=2;d<n;d*=2){map<int,int>m;for(int i=1;i<n;i+=2)if(i>=d)m[i]=i-d;L.push_back(m);}map<int,int>q;for(int i=2;i<n;i+=2)q[i]=i-1;L.push_back(q);}
 if(k.substr(0,2)=="lf"){int sp=stoi(k.substr(2));/* Brent-Kung for the first levels, Sklansky on every sp-th bit, then fill in */
   for(int d=1;d<sp;d*=2){map<int,int>m;for(int i=0;i<n;i++)if(i%(2*d)==2*d-1)m[i]=i-d;L.push_back(m);}
   for(int d=sp;d<N-1;d*=2){map<int,int>m;for(int i=sp-1;i<n;i+=sp)if(i&d)m[i]=i/d*d-1;L.push_back(m);}
   for(int d=sp/2;d>=1;d/=2){map<int,int>m;for(int i=2*d;i<n;i++)if(i%(2*d)==d-1)m[i]=i-d;L.push_back(m);}}
 if(k.substr(0,2)=="ev"){/* like lf2 but carry-in counts as column 0, so pairs end on even bits */ int sp=stoi(k.substr(2)),n=N;vector<map<int,int>> L2;
   for(int d=1;d<sp;d*=2){map<int,int>m;for(int i=0;i<n;i++)if(i%(2*d)==2*d-1)m[i]=i-d;L2.push_back(m);}
   for(int d=sp;d<N;d*=2){map<int,int>m;for(int i=sp-1;i<n;i+=sp)if(i&d)m[i]=i/d*d-1;L2.push_back(m);}
   for(int d=sp/2;d>=1;d/=2){map<int,int>m;for(int i=2*d;i<n;i++)if(i%(2*d)==d-1)m[i]=i-d;L2.push_back(m);}
   vector<int> sp2(n);iota(sp2.begin(),sp2.end(),0);for(auto&m:L2){auto o=sp2;for(auto&[i,j]:m){sp2[i]=o[j];g[i]|=u128(1)<<o[j];}}legal(g);return g;}
 if(k=="ripple"){for(int i=1;i<n;i++)L.push_back({{i,i-1}});}
 vector<int> sp(n);iota(sp.begin(),sp.end(),0);sp[0]=-1;R(0,-1);for(auto&m:L){auto o=sp;for(auto&[i,j]:m){sp[i]=o[j];R(i,o[j]);}}
 legal(g);return g;}
vector<int> SP;static bool FZ=getenv("FZ");
void force(G&g){for(size_t i=1;i<SP.size();i++){int m=SP[i]+1,c=SP[i-1]+2;g[m]&=~((u128(1)<<c)-1);g[m]|=(u128(1)<<c)|1;}}
bool spineok(const G&g){for(size_t i=1;i<SP.size();i++){int m=SP[i]+1,c=SP[i-1]+2;if((g[m]&((u128(1)<<(c+1))-1))!=((u128(1)<<c)|1))return 0;}return 1;}
int nodes(const G&g){int t=0;for(int m=1;m<N;m++)t+=pop(g[m])-1;return t;}
int depth(const G&g){vector<vector<int>> d(N,vector<int>(N,0));int r=0;for(int m=1;m<N;m++){int k=m;for(int l=m-1;l>=0;l--)if(g[m]>>l&1){d[m][l]=1+max(d[m][k],d[k-1][l]);k=l;}r=max(r,d[m][0]);}return r;}
void save(const NL&n,const Des&d,string f,string top,float D){ofstream o(f);auto nm=[&](int q){return n.name[q]!=""&&n.drv[q]>=0&&n.I[n.drv[q]].f!=DFF?n.name[q]:n.drv[q]>=0&&n.I[n.drv[q]].f==DFF?n.name[n.I[n.drv[q]].in[0]]:"n"+to_string(q);};
 o<<"// "<<top<<": "<<nodes(d.g)<<" merge gates, "<<depth(d.g)<<" levels. rows (bit:lowest bits covered, -1 = carry-in):\n//";for(int m=1;m<N;m++){o<<" "<<m-1<<":"<<((d.flip[m]>>m&1)?"x,":"");for(int l=m-1;l>=0;l--)if(d.g[m]>>l&1)o<<l-1<<((d.flip[m]>>l&1)?"+":"")<<((d.iso[m]>>l&1)?"*":"")<<",";}
 o<<"\nmodule "<<top<<" (input wire clk, input wire ["<<BW-1<<":0] a, b, input wire cin, output reg ["<<BW-1<<":0] sum, output reg cout);\n    reg ["<<BW-1<<":0] ra, rb; reg rc; wire ["<<BW-1<<":0] s; wire c;\n    always @(posedge clk) begin ra <= a; rb <= b; rc <= cin; sum <= s; cout <= c; end\n    add32 u (.a(ra), .b(rb), .cin(rc), .sum(s), .cout(c));\nendmodule\nmodule add32 (input wire ["<<BW-1<<":0] a, input wire ["<<BW-1<<":0] b, input wire cin, output wire ["<<BW-1<<":0] sum, output wire cout);\n";
 map<string,vector<string>> P={{"inv",{"A"}},{"buf",{"A"}},{"nand2",{"A","B"}},{"nor2",{"A","B"}},{"a21oi",{"A1","A2","B1"}},{"o21ai",{"A1","A2","B1"}},{"nor2b",{"A","B_N"}},{"nand2b",{"A_N","B"}},{"xor2",{"A","B"}},{"xnor2",{"A","B"}},{"a21o",{"A1","A2","B1"}},{"o21a",{"A1","A2","B1"}},{"and2",{"A","B"}},{"or2",{"A","B"}}};
 int u=0;for(auto&x:n.I){if(x.f==DFF)continue;auto&c=F[x.f][x.s];string z=nm(x.out);if(z[0]=='n')o<<"    wire "<<z<<";\n";bool Y=!(c.f=="buf"||c.f=="xor2"||c.f=="a21o"||c.f=="o21a"||c.f=="and2"||c.f=="or2");
  o<<"    sky130_fd_sc_hd__"<<c.f<<"_"<<c.s<<" u"<<u++<<" (";for(int k=0;k<c.np;k++)o<<"."<<P[c.f][k]<<"("<<nm(x.in[k])<<"), ";o<<"."<<(Y?"Y":"X")<<"("<<z<<"));\n";}
 o<<"endmodule\n";}
Des loadrows(string f){ifstream in(f);string l;getline(in,l);getline(in,l);Des d;d.g.assign(N,0);d.flip.assign(N,0);d.iso.assign(N,0);stringstream ss(l.substr(2));string t;while(ss>>t){int m=stoi(t)+1;stringstream q(t.substr(t.find(':')+1));string v;while(getline(q,v,','))if(v=="x")d.flip[m]|=u128(1)<<m;else if(v!=""){int c=stoi(v)+1;d.g[m]|=u128(1)<<c;if(v.find('+')!=string::npos)d.flip[m]|=u128(1)<<c;if(v.find('*')!=string::npos)d.iso[m]|=u128(1)<<c;}}legal(d.g);return d;}
int main(int c,char**v){load("opt/lib.txt");auto f=[&](const char*s){return FI.at(s);};INV=f("inv");BUF=f("buf");NAND=f("nand2");NOR=f("nor2");AOI=f("a21oi");OAI=f("o21ai");NOR2B=f("nor2b");NAND2B=f("nand2b");XOR=f("xor2");XNOR=f("xnor2");AO=f("a21o");OA=f("o21a");AND=f("and2");OR=f("or2");DFF=f("dfxtp");MAJ=f("maj3");
 string mode=v[1];STA s;NL n;
 auto start=[&](string k){Des d;if(k.find('/')!=string::npos)d=loadrows(k);else{d.g=classic(k);d.flip.assign(N,0);d.iso.assign(N,0);}if(getenv("XALL"))for(int i=1;i<N;i++)d.flip[i]|=u128(1)<<i;return d;};
 if(mode=="show"){for(int i=2;i<c;i++){Des d=start(v[i]);for(int sh:{0,1}){O.share=sh;printf("%-8s share%d nodes %d depth %d :",v[i],sh,nodes(d.g),depth(d.g));build(d,n);loads(n,s);float D0=sta(n,s);printf(" min-size %.3f ns %d mos |",D0,mos(n));for(float T:{2.4f,2.2f,2.0f,1.9f,1.f}){build(d,n);float D=size(n,T,300,s);if(D<=T||T<=1.9f){recover(n,D>T?D+0.01f:T,s);printf(" %.2f:%d",D,mos(n));}}puts("");}}return 0;}
 if(mode=="write"){/* write k share T out top */Des d=start(v[2]);O.share=atoi(v[3]);float T=atof(v[4]);build(d,n);float D=size(n,T,400,s);recover(n,max(T,D+0.005f),s);loads(n,s);D=sta(n,s);save(n,d,v[5],v[6],D);printf("%s nodes %d depth %d est %.3f mos %d area %.0f\n",v[6],nodes(d.g),depth(d.g),D,mos(n),area(n));return 0;}
 /* sa start T seconds seed out top */ Des d=start(v[2]);float T=atof(v[3]);double secs=atof(v[4]);double TT=c>8?atof(v[8]):12;mt19937 r(atoi(v[5]));auto U=[&]{return uniform_real_distribution<double>(0,1)(r);};
 if(getenv("SPINE")){stringstream q(getenv("SPINE"));string v;while(getline(q,v,','))SP.push_back(stoi(v));for(int k=0;k<40;k++){force(d.g);legal(d.g);if(spineok(d.g))break;
   // drop rows' splits that ask a spine row for a forbidden group
   for(size_t i=1;i<SP.size();i++){int lo=SP[i-1]+2;for(int m=1;m<N;m++){bool sp=0;for(int z:SP)sp|=m==z+1;if(sp)continue;if(d.g[m]>>(SP[i]+2)&1&&SP[i]+2<=m)for(int l=1;l<lo;l++)d.g[m]&=~(u128(1)<<l);}}}
   if(!spineok(d.g)){printf("cannot force spine\n");return 1;}for(int m=0;m<N;m++)d.flip[m]&=d.g[m]|(u128(1)<<m),d.iso[m]&=d.g[m];}
 auto cost=[&](const Des&d,NL&n){build(d,n);float D=size(n,T,80,s);return mos(n)+0.3*area(n)+max(0.f,D-T)*4000+(D>T?20:0);};
 double cur=cost(d,n);Des bd=d;double bc=cur;auto t0=chrono::steady_clock::now();long it=0;
 while(1){double el=getenv("ITERS")?it/atof(getenv("ITERS")):chrono::duration<double>(chrono::steady_clock::now()-t0).count()/secs;if(el>=1)break;double temp=TT*pow(0.05,el);it++;Des e=d;int k=1+(U()<.5)+(U()<.3);
  while(k--){int m=2+r()%(N-2),l;if(getenv("XB")&&U()<.25){m=1+r()%(N-1);e.flip[m]^=u128(1)<<m;continue;}if(FZ){l=r()%m;if(e.g[m]>>l&1)(U()<.5?e.flip:e.iso)[m]^=u128(1)<<l;continue;}if(U()<.35){l=r()%m;if(U()<.5)l=0;if(e.g[m]>>l&1)(U()<.5?e.flip:e.iso)[m]^=u128(1)<<l;}else{l=1+r()%(m-1);e.g[m]^=u128(1)<<l;}}
  force(e.g);legal(e.g);if(!spineok(e.g))continue;for(int m=0;m<N;m++)e.flip[m]&=e.g[m]|(u128(1)<<m),e.iso[m]&=e.g[m];if(e.g==d.g&&e.flip==d.flip&&e.iso==d.iso)continue;double x=cost(e,n);if(x<cur||U()<exp((cur-x)/temp)){d=e;cur=x;if(x<bc)bc=x,bd=e;}}
 build(bd,n);float D=size(n,T,400,s);recover(n,max(T,D+0.003f),s);loads(n,s);D=sta(n,s);save(n,bd,v[6],v[7],D);printf("%s T %.2f nodes %d depth %d est %.3f mos %d area %.0f cost %.0f iters %ld\n",v[7],T,nodes(bd.g),depth(bd.g),D,mos(n),area(n),bc,it);}
