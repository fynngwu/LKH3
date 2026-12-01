/* Exact Held-Karp with multiplicity and one optimal tour. Verifier's own code. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define MAXN 17
static int n, m;
static int64_t D[MAXN][MAXN];
static int64_t dp[1<<16][16];
static int64_t cnt[1<<16][16];
static int8_t par[1<<16][16];
int main(void){
    if(scanf("%d",&n)!=1||n<3||n>MAXN){fprintf(stderr,"bad n\n");return 2;}
    for(int i=0;i<n;i++)for(int j=0;j<n;j++){long long v;if(scanf("%lld",&v)!=1)return 2;D[i][j]=v;}
    m=n-1;
    int full=(1<<m)-1;
    const int64_t INF=((int64_t)1<<62);
    for(int mask=0;mask<(1<<m);mask++)for(int j=0;j<m;j++){dp[mask][j]=INF;cnt[mask][j]=0;par[mask][j]=-1;}
    for(int j=0;j<m;j++){dp[1<<j][j]=D[0][j+1];cnt[1<<j][j]=1;}
    for(int mask=1;mask<(1<<m);mask++){
        for(int j=0;j<m;j++){
            if(!((mask>>j)&1)||dp[mask][j]>=INF/2)continue;
            int rest=full^mask;
            while(rest){
                int b=rest&-rest; int k=__builtin_ctz(b); int nm=mask|b;
                int64_t c=dp[mask][j]+D[j+1][k+1];
                if(c<dp[nm][k]){dp[nm][k]=c;cnt[nm][k]=cnt[mask][j];par[nm][k]=(int8_t)j;}
                else if(c==dp[nm][k]){cnt[nm][k]+=cnt[mask][j];}
                rest^=b;
            }
        }
    }
    int64_t best=INF,tot=0;int jb=-1;
    for(int j=0;j<m;j++){int64_t c=dp[full][j]+D[j+1][0];
        if(c<best){best=c;tot=cnt[full][j];jb=j;} else if(c==best){tot+=cnt[full][j];}}
    if(best>=INF/2){fprintf(stderr,"DP fail\n");return 3;}
    int64_t nund=(n>2)?tot/2:tot;
    printf("%lld %lld\n",(long long)best,(long long)nund);
    /* reconstruct one tour (0-based) */
    int order[MAXN],k=0,mask=full,j=jb;
    while(j>=0){order[k++]=j+1;int pj=par[mask][j];mask^=(1<<j);j=pj;}
    printf("0");
    for(int i=k-1;i>=0;i--)printf(" %d",order[i]);
    printf("\n");
    return 0;
}
