// Gate-level simplifier for the 32-bit adder. Starts from a structural sky130 netlist and keeps rewriting it:
// any gate may be replaced by any other gate on nearby wires, as long as the 33 outputs stay right (inputs that can never
// matter downstream are ignored). Cost = MOSFETs + 0.3*area while the slow-corner delay estimate meets the target.
#include <bits/stdc++.h>
using namespace std; typedef uint64_t u64;
#ifndef BW
#define BW 32
#endif
const int W=BW>32?128:64,NP=64*W,PI=2*BW+1,MAXN=BW>32?1500:700;typedef unsigned __int128 u128;typedef conditional<(BW>32),u64,unsigned>::type UI;
struct Tab{float x[7],y[7],v[49];int ix(const float*a,float p)const{int i=0;while(i<5&&a[i+1]<p)i++;return i;}
 float at(int i,float u,int j,float w)const{const float*p=v+i*7+j;return (p[0]*(1-u)+p[7]*u)*(1-w)+(p[1]*(1-u)+p[8]*u)*w;}};
struct Arc{int pin,sn;Tab t[4];};struct Cell{int s,mos,np;float area,cap[5];vector<Arc>a;};
struct Fam{string n,o;int np;unsigned tt;vector<string>pins;vector<Cell>c;};vector<Fam>F;map<string,int>FI;
void load(const char*f){ifstream in(f);string n;while(in>>n){Cell c;string o;in>>c.s>>c.mos>>c.area>>o>>c.np;vector<string>p(c.np);for(auto&q:p)in>>q;for(int i=0;i<c.np;i++)in>>c.cap[i];unsigned tt;int na;in>>tt>>na;c.a.resize(na);
 for(auto&a:c.a){in>>a.pin>>a.sn;for(auto&t:a.t){for(auto&q:t.x)in>>q;for(auto&q:t.y)in>>q;for(auto&q:t.v)in>>q;}}
 if(!FI.count(n)){FI[n]=F.size();F.push_back({n,o,c.np,tt,p,{}});}F[FI[n]].c.push_back(c);}}
int DFF; float W0=2.0,W1=1.6,W2=0.25;const float DLOAD=1.9;
struct G{short f,s;short in[5];};
struct NLst{int n=0;G g[MAXN];short out[BW+1];}; // gate i drives net PI+i, gates kept in topological order
struct Sig{u64 w[W];};
struct St{NLst n;float at[2][MAXN+PI],sl[2][MAXN+PI],cap[MAXN+PI];int fo[MAXN+PI];short fr[2][MAXN+PI];signed char fe[2][MAXN+PI];float D;int wo,we;};
Sig pat[PI],gold[BW+1];mt19937_64 R;double U(){return (R()>>11)*0x1.0p-53;}
void setpat(int j,UI a,UI b,int c){if(BW<32){a&=(UI)((1ull<<(BW&31))-1);b&=(UI)((1ull<<(BW&31))-1);}for(int i=0;i<BW;i++){auto s=[&](Sig&g,int v){g.w[j>>6]=(g.w[j>>6]&~(1ull<<(j&63)))|((u64)v<<(j&63));};s(pat[i],a>>i&1);s(pat[BW+i],b>>i&1);if(!i)s(pat[2*BW],c);
  u128 e=(u128)a+b+c;if(!i)for(int k=0;k<BW+1;k++)s(gold[k],e>>k&1);}}
void rnd(UI&a,UI&b,int&c){double ps[]={.5,.65,.8,.9,.95,.98};double p=ps[R()%6];a=b=0;for(int i=0;i<BW;i++){UI x;if(U()<p)x=1+R()%2;else x=(R()&1)*3;a|=(UI)(x&1)<<i;b|=(UI)(x>>1)<<i;}c=R()&1;}
void initpat(){int j=0;for(int i=0;i<=BW;i++)for(int k=i;k<=BW&&j<NP/2;k++){UI p=(UI)((k>=BW?0:(1ull<<k))-(i>=BW?0:(1ull<<i)));UI r=R();UI a=r&p,b=~r&p;if(i>0){a|=(UI)1<<(i-1);b|=(UI)1<<(i-1);}int c=i==0;if(R()%3==0){UI h=k>=BW-1?0:(UI)~(UI)0<<(k+1);a|=R()&h;b|=R()&h;}setpat(j++,a,b,c);}
 for(;j<NP;j++){UI a,b;int c;rnd(a,b,c);setpat(j,a,b,c);}}
inline void ev(unsigned tt,int np,const Sig*const*in,Sig&o){for(int k=0;k<W;k++){u64 r=0;u64 v[5];for(int i=0;i<np;i++)v[i]=in[i]->w[k];
  // Shannon expansion on the truth table
  u64 m[32];int sz=1<<np;for(int i=0;i<sz;i+=2){int q=tt>>i&3;m[i/2]=q==0?0:q==3?~0ull:q==2?v[0]:~v[0];}for(int l=1;l<np;l++){sz>>=1;for(int i=0;i<sz/2;i++)m[i]=(m[2*i]&~v[l])|(m[2*i+1]&v[l]);}
  if(np==1){r=(tt==2)?v[0]:~v[0];}else r=m[0];o.w[k]=r;}}
void sim(const NLst&n,Sig*s,int from=0){for(int i=from;i<n.n;i++){const Sig*p[5];auto&g=n.g[i];int np=F[g.f].np;for(int k=0;k<np;k++)p[k]=s+g.in[k];ev(F[g.f].tt,np,p,s[PI+i]);}}
bool ok(const NLst&n,const Sig*s){for(int o=0;o<BW+1;o++)if(memcmp(&s[n.out[o]],&gold[o],sizeof(Sig)))return 0;return 1;}
void gate(St&S,int i){auto&n=S.n;auto&x=n.g[i];auto&c=F[x.f].c[x.s];int o=PI+i;float L=S.cap[o];float A[2]={-1,-1},Z[2]={0,0};short fr[2]={-1,-1};char fe[2]={0,0};int jj=-1;float w=0;
 {auto&t=c.a[0].t[0];jj=t.ix(t.y,L);w=(L-t.y[jj])/(t.y[jj+1]-t.y[jj]);}
 for(auto&a:c.a){int q=x.in[a.pin];auto&t0=a.t[0];for(int ie=0;ie<2;ie++){float sl=S.sl[ie][q];int ii=t0.ix(t0.x,sl);float u=(sl-t0.x[ii])/(t0.x[ii+1]-t0.x[ii]);
   for(int e=0;e<2;e++){if(a.sn>0&&e!=ie)continue;if(a.sn<0&&e==ie)continue;float d=S.at[ie][q]+a.t[e].at(ii,u,jj,w),t=a.t[2+e].at(ii,u,jj,w);if(d>A[e])A[e]=d,fr[e]=a.pin,fe[e]=ie;if(t>Z[e])Z[e]=t;}}}
 for(int e:{0,1})S.at[e][o]=A[e],S.sl[e][o]=Z[e],S.fr[e][o]=fr[e],S.fe[e][o]=fe[e];}
void sta(St&S){auto&n=S.n;int T=PI+n.n;fill(S.cap,S.cap+T,0);fill(S.fo,S.fo+T,0);for(int i=0;i<n.n;i++){auto&x=n.g[i];auto&c=F[x.f].c[x.s];for(int k=0;k<c.np;k++)S.cap[x.in[k]]+=c.cap[k],S.fo[x.in[k]]++;}
 for(int o:n.out)S.cap[o]+=DLOAD,S.fo[o]++;short cl[MAXN+PI],lo[MAXN+PI],hi[MAXN+PI];for(int i=0;i<BW;i++)cl[i]=cl[BW+i]=i;cl[2*BW]=0;for(int i=0;i<n.n;i++){int m=0;for(int k=0;k<F[n.g[i].f].np;k++)m=max<int>(m,cl[n.g[i].in[k]]);cl[PI+i]=m;}
 for(int i=0;i<T;i++)lo[i]=hi[i]=cl[i];for(int i=0;i<n.n;i++)for(int k=0;k<F[n.g[i].f].np;k++){int q=n.g[i].in[k];hi[q]=max(hi[q],cl[PI+i]);lo[q]=min(lo[q],cl[PI+i]);}for(int o=0;o<BW;o++)hi[n.out[o]]=max<short>(hi[n.out[o]],o);
 for(int i=0;i<T;i++)if(S.fo[i])S.cap[i]+=W0+W1*(S.fo[i]-1)+W2*(hi[i]-lo[i]);
 auto&d=F[DFF].c[0].a[0];for(int i=0;i<PI;i++)for(int e:{0,1}){auto&t=d.t[e];int ii=t.ix(t.x,.09f),j=t.ix(t.y,S.cap[i]);float u=(.09f-t.x[ii])/(t.x[ii+1]-t.x[ii]),w=(S.cap[i]-t.y[j])/(t.y[j+1]-t.y[j]);S.at[e][i]=t.at(ii,u,j,w);S.sl[e][i]=d.t[2+e].at(ii,u,j,w);S.fr[e][i]=-1;}
 for(int i=0;i<n.n;i++)gate(S,i);S.D=0;for(int o:n.out)for(int e:{0,1}){float v=S.at[e][o]+.12f*S.sl[e][o];if(v>S.D)S.D=v,S.wo=o,S.we=e;}}
int mos(const NLst&n){int t=0;for(int i=0;i<n.n;i++)t+=F[n.g[i].f].c[n.g[i].s].mos;return t;}
float area(const NLst&n){float t=0;for(int i=0;i<n.n;i++)t+=F[n.g[i].f].c[n.g[i].s].area;return t;}
// drop dead gates and re-sort topologically
bool norm(NLst&n){static thread_local vector<int>st;vector<char>v(n.n,0);vector<short>m(n.n,-1);NLst r;bool cyc=0;function<void(int)>go=[&](int q){if(q<PI||cyc)return;q-=PI;if(v[q]==2)return;if(v[q]==1){cyc=1;return;}v[q]=1;for(int k=0;k<F[n.g[q].f].np;k++)go(n.g[q].in[k]);if(cyc)return;v[q]=2;m[q]=PI+r.n;G x=n.g[q];for(int k=0;k<F[x.f].np;k++)if(x.in[k]>=PI)x.in[k]=m[x.in[k]-PI];r.g[r.n++]=x;};
 for(int o=0;o<BW+1&&!cyc;o++){go(n.out[o]);if(!cyc)r.out[o]=n.out[o]>=PI?m[n.out[o]-PI]:n.out[o];}if(cyc)return 0;n=r;return 1;}
double T=2.0,PEN=4000,IT=0;
double cost(const St&S){return mos(S.n)+.3*area(S.n)+max(0.,S.D-T)*PEN;}
// col = highest bit a net depends on
void cols(const NLst&n,short*c){for(int i=0;i<BW;i++)c[i]=c[BW+i]=i;c[2*BW]=-1;for(int i=0;i<n.n;i++){int m=-1;for(int k=0;k<F[n.g[i].f].np;k++)m=max<int>(m,c[n.g[i].in[k]]);c[PI+i]=m;}}
vector<int>FAMS;u64 SPM=0; // bits the carry to bit 31 may stop at
bool spine(const NLst&n){if(!SPM)return 1;static short c[PI+MAXN];static char ci[PI+MAXN],in[PI+MAXN];cols(n,c);int T=PI+n.n;fill(ci,ci+T,0);fill(in,in+T,0);ci[2*BW]=1;for(int i=0;i<n.n;i++)for(int k=0;k<F[n.g[i].f].np;k++)ci[PI+i]|=ci[n.g[i].in[k]];in[n.out[BW-1]]=1;u64 h=0;
 for(int i=n.n-1;i>=0;i--)if(in[PI+i]&&ci[PI+i]){if(c[PI+i]>=0)h|=1ull<<c[PI+i];for(int k=0;k<F[n.g[i].f].np;k++)in[n.g[i].in[k]]=1;}return h==SPM;}
struct Pre{vector<array<int,2>>c[6];};vector<Pre>PR; // const cofactors with first d pins assigned
void prep(){PR.resize(F.size());for(size_t f=0;f<F.size();f++)for(int d=1;d<=F[f].np;d++)for(int v=0;v<1<<d;v++){int a=0,b=0;for(int r=0;r<1<<(F[f].np-d);r++)(F[f].tt>>(v|r<<d)&1?a:b)++;if(!a)PR[f].c[d].push_back({v,0});if(!b)PR[f].c[d].push_back({v,1});}
 // drop cofactors already implied by a shorter prefix
 for(auto&p:PR)for(int d=5;d>1;d--){vector<array<int,2>>k;for(auto&x:p.c[d]){bool imp=0;for(int e=1;e<d;e++)for(auto&y:p.c[e])if(y[0]==(x[0]&((1<<e)-1)))imp=1;if(!imp)k.push_back(x);}p.c[d]=k;}}
struct Find{const Sig*s;const Sig*f,*care;vector<short>*C;int fam;short in[5];vector<array<short,5>>sol;int lim,must,budget;
 bool bad(int d){for(int k=0;k<W;k++){u64 f1=f->w[k]&care->w[k],f0=~f->w[k]&care->w[k],b=0;u64 v[5];for(int i=0;i<d;i++)v[i]=s[in[i]].w[k];for(auto&c:PR[fam].c[d]){u64 m=c[1]?f0:f1;for(int i=0;i<d;i++)m&=c[0]>>i&1?v[i]:~v[i];b|=m;}if(b)return 1;}return 0;}
 void go(int d){int np=F[fam].np;if(d==np){if(must>=0){bool h=0;for(int i=0;i<np;i++)h|=in[i]==must;if(!h)return;}array<short,5>a{};copy(in,in+np,a.begin());sol.push_back(a);return;}
  for(short q:*C){if((int)sol.size()>=lim||budget<=0)return;bool dup=0;for(int i=0;i<d;i++)dup|=in[i]==q;if(dup)continue;in[d]=q;budget--;if(!bad(d+1))go(d+1);}}};
void parse(string fn,NLst&n){ifstream in(fn);stringstream b;b<<in.rdbuf();string t=b.str();t=t.substr(t.find("module add32"));map<string,int>id;for(int i=0;i<BW;i++)id["a["+to_string(i)+"]"]=i,id["b["+to_string(i)+"]"]=BW+i;id["cin"]=2*BW;
 regex re(R"(sky130_fd_sc_hd__(\w+)_(\d+) \w+ \(([^;]*)\);)"),rp(R"(\.(\w+)\(([^)]*)\))");struct X{int f,s;vector<string>in;};vector<X>g;
 for(sregex_iterator i(t.begin(),t.end(),re),e;i!=e;++i){X x;if(!FI.count((*i)[1])){cerr<<"no cell "<<(*i)[1]<<endl;exit(1);}x.f=FI[(*i)[1]];x.s=0;auto&Fm=F[x.f];for(size_t k=0;k<Fm.c.size();k++)if(Fm.c[k].s<=stoi((*i)[2]))x.s=k;x.in.resize(Fm.np);string a=(*i)[3];for(sregex_iterator j(a.begin(),a.end(),rp);j!=e;++j){string p=(*j)[1],w=(*j)[2];if(p==Fm.o)id[w]=PI+g.size();else x.in[find(Fm.pins.begin(),Fm.pins.end(),p)-Fm.pins.begin()]=w;}g.push_back(x);}
 n.n=g.size();for(int i=0;i<n.n;i++){n.g[i].f=g[i].f;n.g[i].s=g[i].s;for(size_t k=0;k<g[i].in.size();k++)n.g[i].in[k]=id.at(g[i].in[k]);}for(int o=0;o<BW;o++)n.out[o]=id.at("sum["+to_string(o)+"]");n.out[BW]=id.at("cout");if(!norm(n)){cerr<<"cycle\n";exit(1);}}
void save(const St&S,string f,string top){auto&n=S.n;ofstream o(f);vector<string>nm(PI+n.n);for(int i=0;i<BW;i++)nm[i]="a["+to_string(i)+"]",nm[BW+i]="b["+to_string(i)+"]";nm[2*BW]="cin";for(int i=0;i<n.n;i++)nm[PI+i]="n"+to_string(i);string as;
 for(int i=0;i<BW+1;i++){string z=i<BW?"sum["+to_string(i)+"]":"cout";int q=n.out[i];if(q>=PI&&nm[q][0]=='n')nm[q]=z;else as+="    assign "+z+" = "+nm[q]+";\n";}
 o<<"// "<<top<<": "<<n.n<<" gates, "<<mos(n)<<" MOSFETs, "<<area(n)<<" um2, estimated "<<S.D<<" ns before layout (slow corner)\nmodule "<<top<<" (input wire clk, input wire ["<<BW-1<<":0] a, b, input wire cin, output reg ["<<BW-1<<":0] sum, output reg cout);\n    reg ["<<BW-1<<":0] ra, rb; reg rc; wire ["<<BW-1<<":0] s; wire c;\n    always @(posedge clk) begin ra <= a; rb <= b; rc <= cin; sum <= s; cout <= c; end\n    add32 u (.a(ra), .b(rb), .cin(rc), .sum(s), .cout(c));\nendmodule\nmodule add32 (input wire ["<<BW-1<<":0] a, input wire ["<<BW-1<<":0] b, input wire cin, output wire ["<<BW-1<<":0] sum, output wire cout);\n";
 for(int i=0;i<n.n;i++)if(nm[PI+i][0]=='n')o<<"    wire "<<nm[PI+i]<<";\n";for(int i=0;i<n.n;i++){auto&x=n.g[i];auto&m=F[x.f];o<<"    sky130_fd_sc_hd__"<<m.n<<"_"<<m.c[x.s].s<<" u"<<i<<" (";for(int k=0;k<m.np;k++)o<<"."<<m.pins[k]<<"("<<nm[x.in[k]]<<"), ";o<<"."<<m.o<<"("<<nm[PI+i]<<"));\n";}o<<as<<"endmodule\n";}
bool deep(const NLst&n,int rounds,bool learn){ // fresh random patterns; learn failing ones
 static Sig sp[PI],sg[BW+1];static vector<Sig>s(PI+MAXN);memcpy(sp,pat,sizeof pat);memcpy(sg,gold,sizeof gold);bool good=1;vector<array<UI,3>>fail;
 for(int r=0;r<rounds;r++){initpat();vector<array<UI,3>>t;for(int j=0;j<NP;j++)if(r%4){UI a,b;int c;rnd(a,b,c);setpat(j,a,b,c);}
  copy(pat,pat+PI,s.begin());sim(n,s.data());for(int k=0;k<W;k++){u64 e=0;for(int o=0;o<BW+1;o++)e|=s[n.out[o]].w[k]^gold[o].w[k];while(e&&fail.size()<200){int b=__builtin_ctzll(e);e&=e-1;UI a=0,c=0;for(int i=0;i<BW;i++)a|=(UI)(pat[i].w[k]>>b&1)<<i,c|=(UI)(pat[BW+i].w[k]>>b&1)<<i;fail.push_back({a,c,(UI)(pat[2*BW].w[k]>>b&1)});good=0;}}}
 memcpy(pat,sp,sizeof pat);memcpy(gold,sg,sizeof gold);if(learn)for(auto&f:fail)setpat(NP/2+R()%(NP/2),f[0],f[1],f[2]);return good;}
int main(int c,char**v){load("opt/lib2.txt");DFF=FI["dfxtp"];prep();
 // gs start.v T secs seed out.v top temp mode   mode: full | size (sizes only) | std (only the cells the 28 Dec hybrids used)
 string mode=c>8?v[8]:"full";T=atof(v[2]);double secs=atof(v[3]);R.seed(atoi(v[4]));double T0=atof(v[7]);if(getenv("W0"))W0=atof(getenv("W0"));
 if(getenv("ITERS"))IT=atof(getenv("ITERS"));set<string>base{"inv","nand2","nor2","a21oi","o21ai","nand2b","nor2b","xor2","xnor2","a21o","o21a","and2","or2"};
 for(size_t f=0;f<F.size();f++)if((int)f!=DFF&&F[f].n!="buf"&&(mode!="std"||base.count(F[f].n)))FAMS.push_back(f);
 static St S,B,N,CK;parse(v[1],S.n);if(getenv("SPINE")){stringstream q(getenv("SPINE"));string z;while(getline(q,z,','))SPM|=1ull<<stoi(z);if(!spine(S.n)){printf("start breaks spine\n");return 1;}}static Sig s[PI+MAXN];initpat();copy(pat,pat+PI,s);sim(S.n,s);if(!ok(S.n,s)||!deep(S.n,40,0)){printf("start netlist WRONG %s\n",v[1]);return 1;}
 sta(S);double cur=cost(S);printf("start %s: %d gates %d mos %.0f um2 %.3f ns\n",v[1],S.n.n,mos(S.n),area(S.n),S.D);fflush(stdout);B=S;CK=S;double bc=cur;
 auto t0=chrono::steady_clock::now();long it=0,acc=0,back=0;double temp=T0,el=0;int phase=0;short col[PI+MAXN];static Sig tmp[PI+MAXN];vector<char>tfo;map<string,array<long,2>>stat;
 while(1){if(it%64==0){el=IT?it/IT:chrono::duration<double>(chrono::steady_clock::now()-t0).count()/secs;if(el>=1)break;temp=T0*pow(.02,el);int ph=el*200;if(ph!=phase){phase=ph;
    if(!deep(S.n,12,1)||!deep(B.n,12,1)){back++;S=CK;if(!deep(B.n,12,1)){B=CK;bc=cost(B);}copy(pat,pat+PI,s);sim(S.n,s);cur=cost(S);if(cur<bc&&0)bc=cur;}
    else CK=B; copy(pat,pat+PI,s);sim(S.n,s);if(!ok(S.n,s)){S=CK;sim(S.n,s);cur=cost(S);}}}
  it++;double u=U();
  if(mode=="size"||u<.45){ // sizes
   int i=R()%S.n.n;int dir=U()<.5?1:-1;if(S.D>T-.02&&U()<.6){vector<int>p;int o=S.wo,e=S.we;while(o>=PI){p.push_back(o-PI);auto&x=S.n.g[o-PI];int k=S.fr[e][o];int e2=S.fe[e][o];o=x.in[k];e=e2;}if(p.empty())continue;i=p[R()%p.size()];dir=1;}
   auto&x=S.n.g[i];int z=x.s+dir;if(z<0||z>=(int)F[x.f].c.size())continue;N=S;N.n.g[i].s=z;sta(N);double q=cost(N);if(q<=cur||U()<exp((cur-q)/temp)){memcpy(&S,&N,sizeof S);cur=q;}
  }else{int i=R()%S.n.n;if(U()<.3&&S.wo>=PI){int o=S.wo,e=S.we,h=R()%12;while(o>=PI){i=o-PI;if(!h--)break;auto&x=S.n.g[i];int k=S.fr[e][o],e2=S.fe[e][o];o=x.in[k];e=e2;}}
   auto&n=S.n;tfo.assign(PI+n.n,0);tfo[PI+i]=1;for(int j=i+1;j<n.n;j++)for(int k=0;k<F[n.g[j].f].np;k++)if(tfo[n.g[j].in[k]])tfo[PI+j]=1;
   // care set of net i, or of only one of its loads (then the gate is duplicated)
   int only=-1,onlyp=0;if(U()<.15&&S.fo[PI+i]>1){vector<array<int,2>>us;for(int j=i+1;j<n.n;j++)for(int k=0;k<F[n.g[j].f].np;k++)if(n.g[j].in[k]==PI+i)us.push_back({j,k});if(us.size()){auto z=us[R()%us.size()];only=z[0];onlyp=z[1];}}
   Sig care;memset(&care,0,sizeof care);Sig fl;for(int k=0;k<W;k++)fl.w[k]=~s[PI+i].w[k];tmp[PI+i]=fl;vector<char>ch(PI+n.n,0);ch[PI+i]=1;
   for(int j=i+1;j<n.n;j++){if(!tfo[PI+j])continue;auto&g=n.g[j];int np=F[g.f].np;const Sig*p[5];bool any=0;for(int k=0;k<np;k++){bool h=ch[g.in[k]];if(only>=0&&g.in[k]==PI+i)h=(j==only&&k==onlyp);p[k]=h?tmp+g.in[k]:s+g.in[k];any|=h;}if(!any)continue;ev(F[g.f].tt,np,p,tmp[PI+j]);if(memcmp(tmp+PI+j,s+PI+j,sizeof(Sig)))ch[PI+j]=1;}
   if(only<0||1)for(int o:n.out)if(ch[o]&&!(only>=0&&o==PI+i))for(int k=0;k<W;k++)care.w[k]|=tmp[o].w[k]^s[o].w[k];
   cols(n,col);int cc=col[PI+i];vector<short>C,near;vector<char>in(PI+n.n,0);auto put=[&](int q){if(!tfo[q]&&!in[q]&&C.size()<40){in[q]=1;C.push_back(q);}};auto&g=n.g[i];
   for(int k=0;k<F[g.f].np;k++){put(g.in[k]);if(g.in[k]>=PI){auto&h=n.g[g.in[k]-PI];for(int z=0;z<F[h.f].np;z++)put(h.in[z]);}}
   for(int j=i+1;j<n.n;j++){bool h=0;for(int k=0;k<F[n.g[j].f].np;k++)h|=n.g[j].in[k]==PI+i;if(h)for(int k=0;k<F[n.g[j].f].np;k++)put(n.g[j].in[k]);}
   for(int q=0;q<PI+n.n;q++)if(!tfo[q]&&!in[q]&&col[q]<=cc+1&&col[q]>=cc-(int)(1+R()%4))near.push_back(q);shuffle(near.begin(),near.end(),R);for(short q:near)put(q);shuffle(C.begin(),C.end(),R);
   N.n=n;int nw=-1;string kind;double w=U();
   if(w<.12){ // use an existing wire instead
     vector<short>sol;for(int q=0;q<PI+n.n;q++)if(!tfo[q]){bool bad=0;for(int k=0;k<W&&!bad;k++)bad=(s[q].w[k]^s[PI+i].w[k])&care.w[k];if(!bad)sol.push_back(q);}if(sol.empty())continue;nw=sol[R()%sol.size()];kind="wire";
   }else{int must=-1;Sig hs;
     if(w>.6&&N.n.n<MAXN-3){ // add one helper gate, then look for a gate that uses it
       static const vector<string>hn{"inv","inv","nand2","nor2","nand2","nor2","a21oi","o21ai","nand2b","nor2b","nand3","nor3","and2","or2"};int hf=FI[hn[R()%hn.size()]];if(mode=="std"&&!count(FAMS.begin(),FAMS.end(),hf))continue;
       G h{};h.f=hf;h.s=0;int np=F[hf].np;if((int)C.size()<np+1)continue;const Sig*p[5];for(int k=0;k<np;k++){bool d;do{h.in[k]=C[R()%C.size()];d=0;for(int z=0;z<k;z++)d|=h.in[z]==h.in[k];}while(d);p[k]=s+h.in[k];}
       must=PI+N.n.n;N.n.g[N.n.n++]=h;ev(F[hf].tt,np,p,s[must]);C.insert(C.begin()+R()%2*(C.size()/2),must);}
     Find Q;Q.s=s;Q.f=s+PI+i;Q.care=&care;Q.C=&C;Q.lim=must>=0?30:12;Q.must=must;Q.budget=must>=0?2500:4000;Q.fam=FAMS[R()%FAMS.size()];if(U()<.25)Q.fam=g.f;Q.go(0);if(Q.sol.empty())continue;auto a=Q.sol[R()%Q.sol.size()];kind=F[Q.fam].n;
     G x{};x.f=Q.fam;x.s=min<int>(g.s,F[Q.fam].c.size()-1);if(U()<.2)x.s=0;copy(a.begin(),a.end(),x.in);if(N.n.n>=MAXN-1)continue;nw=PI+N.n.n;N.n.g[N.n.n++]=x;}
   if(only>=0)N.n.g[only].in[onlyp]=nw;else{for(int j=0;j<n.n;j++)for(int k=0;k<F[N.n.g[j].f].np;k++)if(N.n.g[j].in[k]==PI+i)N.n.g[j].in[k]=nw;for(auto&o:N.n.out)if(o==PI+i)o=nw;}
   if(!norm(N.n)||!spine(N.n))continue;sta(N);double q=cost(N);if(q<=cur||U()<exp((cur-q)/temp)){static Sig s2[PI+MAXN];copy(pat,pat+PI,s2);sim(N.n,s2);if(!ok(N.n,s2))continue;acc++;stat[kind][0]++;S=N;memcpy(s,s2,sizeof(Sig)*(PI+N.n.n));cur=q;}}
  if(cur<bc-1e-6){bc=cur;B=S;}}
 bool good=deep(B.n,1500,1);if(!good){B=CK;good=deep(B.n,1500,1);}sta(B);save(B,v[5],v[6]);
 printf("%s T %.2f est %.3f gates %d mos %d area %.0f iters %ld acc %ld back %ld check %s |",v[6],T,B.D,B.n.n,mos(B.n),area(B.n),it,acc,back,good?"OK":"WRONG");map<string,int>u;for(int i=0;i<B.n.n;i++)u[F[B.n.g[i].f].n]++;for(auto&k:u)printf(" %s:%d",k.first.c_str(),k.second);puts("");return !good;}
