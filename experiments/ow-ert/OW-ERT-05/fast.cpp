#include <algorithm>
#include <cstring>
using namespace std;
extern "C" int sim(const signed char* initial,const signed char* coins,int mask,int delay,int nob){
 int s[576],w[576]={},next[576],total[576],first[576],last[576],da=0,db=0;
 int nb[576][8];
 for(int i=0;i<576;i++){
  s[i]=(nob&&initial[i]==2)?0:initial[i];
  int k=0;
  for(int y=-1;y<2;y++)for(int x=-1;x<2;x++)if(x||y)nb[i][k++]=((i/24+y+24)%24)*24+(i%24+x+24)%24;
 }
 for(int t=0;t<=120;t++){
  bool a=false,b=false;
  for(int i=0;i<576;i++){a|=s[i]==1;b|=s[i]==2;}
  da+=a;db+=b;if(t==120||(!a&&!b))break;
  memset(total,0,sizeof total);
  for(int i=0;i<576;i++)if(s[i]>0)for(int j:nb[i])total[j]++;
  for(int i=0;i<576;i++){
   int c=0;
   if(s[i]==0&&total[i]==2){
    int k=coins[t*576+i];
    for(int j:nb[i])if(s[j]>0&&k--==0){c=s[j];break;}
    if(w[i]>0&&(mask&c))c=0;
   }
   next[i]=s[i]>0?-s[i]:c;
   w[i]=s[i]==-1?delay:(next[i]!=0?0:max(w[i]-1,0));
  }
  memcpy(s,next,sizeof s);
 }
 return da*1000+db;
}
