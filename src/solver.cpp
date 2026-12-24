// Fresh per-run state, deterministic SplitMix64. Work counts tentative placements.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <cassert>
using U=uint64_t;
struct Engine{
 int R[9]{}, C[9]{}, B[9]{}, pos[81]{}, a[81]{}, N=0, used=0, limit=0;
 U state;
 U rand64(){
  U z=(state+=0x9e3779b97f4a7c15ULL);
  z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
  z=(z^(z>>27))*0x94d049bb133111ebULL;
  return z^(z>>31);
 }
 static int box(int j){return j/27*3+(j%9)/3;}
 void toggle(int j,int x){R[j/9]^=x; C[j%9]^=x; B[box(j)]^=x;}
 bool dfs(int n){
  if(!n)return true;
  if(used>=limit)return false;
  int choice=0, mask=0, best=10;
  int ix=int(rand64()%n);
  for(int k=0;k<n;k++){
   int j=pos[ix];int m=511&~(R[j/9]|C[j%9]|B[box(j)]);
   int z=__builtin_popcount(m);
   if(!z)return false;
   if(z<best){best=z;mask=m;choice=ix;if(z==1)break;}
   if(++ix==n)ix=0;
  }
  int j=pos[choice];std::swap(pos[choice],pos[n-1]);
  while(mask && used<limit){
   int tmp=mask;
   if(best>1){int z=int(rand64()%best);while(z--)tmp&=tmp-1;}
   int v=tmp&(-tmp);mask^=v;best--;toggle(j,v);a[j]=v;used++;
   if(dfs(n-1))return true;
   toggle(j,v);a[j]=0;
  }
  std::swap(pos[choice],pos[n-1]);return false;
 }
 bool valid(const char* in)const{
  int r[9]{},c[9]{},b[9]{};
  for(int j=0;j<81;j++){
    int v=a[j];
    if(in[j]!='.' && v!=(1<<(in[j]-'1')))return false;
    r[j/9]|=v;c[j%9]|=v;b[box(j)]|=v;
  }
  for(int j=0;j<9;j++)if(r[j]!=511 || c[j]!=511 || b[j]!=511)return false;
  return true;
 }
};
int main(){
 unsigned long long seed;int reps,limit;char puzzle[83];
 while(std::scanf("%81s %llu %d %d",puzzle,&seed,&reps,&limit)==4){
  Engine init;
  for(int j=0;j<81;j++){
   if(puzzle[j]=='.')init.pos[init.N++]=j;
   else {int a=1<<(puzzle[j]-'1');init.a[j]=a;init.toggle(j,a);}
  }
  for(int t=0;t<reps;t++){
   Engine e=init;e.limit=limit;e.state=U(seed)^U(t)*0xd1342543de82ef95ULL;
   bool ok=e.dfs(e.N);
   bool verified=e.valid(puzzle);
   if(ok!=verified)std::abort();
   std::printf("%d%c",verified?e.used:-e.used,t==reps-1?'\n':' ');
  }
 }
}
