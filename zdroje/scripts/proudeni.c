// Proudění a teplota vzduchu v bytě: síť 10 cm, nestlačitelné proudění se vztlakem (Boussinesq), Smagorinského vířivost, TVD přenos. Volá ho klima_proud.py.
// gcc -Ofast -march=native -fopenmp proudeni.c -o proudeni -lm ; ./proudeni vstup.bin vystup.bin sekundy prumer
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static int nx,ny,nz,sy,sz,N;static float h;
#define I(i,j,k) ((k)*sz+(j)*sy+(i))
typedef struct{int c,osa,typ,skup;float v,f;}Tvar;      // pevná rychlost na stěně buňky: osa 0/1/2, typ 0 výfuk, 1 sání; skup = jednotka; f = přídavná síla na hybnost proudu
typedef struct{float Q,Pmax,tset;int stroj;}Jed;
static inline float lim(float a,float b){float p=a*b;return p>0?2*p/(a+b):0;}
static float *al(void){return calloc(N,4);}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");int hd[6];if(!f||fread(hd,4,6,f)!=6)return 1;nx=hd[0];ny=hd[1];nz=hd[2];int nt=hd[3],nj=hd[4];sy=nx;sz=nx*ny;N=sz*nz;if(!fread(&h,4,1,f))return 1;
 unsigned char*S=malloc(N);float*T=al(),*Tw=al(),*q=al();Tvar*tv=malloc(sizeof(Tvar)*nt);Jed*J=malloc(sizeof(Jed)*nj);if(!fread(S,1,N,f)||!fread(T,4,N,f)||!fread(Tw,4,N,f)||!fread(q,4,N,f)||!fread(tv,sizeof(Tvar),nt,f)||!fread(J,sizeof(Jed),nj,f))return 1;fclose(f);
 float tend=atof(v[3]),tav=atof(v[4]),dt=c>5?atof(v[5]):.02f;int st[3]={1,sy,sz};float*U[3],*W[3],*nu=al(),*p=al(),*d=al(),*T2=al(),*A[4];unsigned char*F[3];for(int a=0;a<3;a++){U[a]=al();W[a]=al();F[a]=calloc(N,1);}for(int a=0;a<4;a++)A[a]=al();
 // F: 1 = volná stěna mezi dvěma vzduchovými buňkami (rychlost U[a][n] je na dolní stěně buňky n)
 for(int a=0;a<3;a++)for(int n=0;n<N;n++)F[a][n]=n>=st[a]&&!S[n]&&!S[n-st[a]];
 for(int i=0;i<nt;i++){U[tv[i].osa][tv[i].c]=tv[i].v;}
 float*D=al();for(int n=0;n<N;n++){int m=0;if(!S[n])for(int a=0;a<3;a++)m+=F[a][n]+(n+st[a]<N?F[a][n+st[a]]:0);D[n]=m?1.f/m:0;}
 int K=(int)(tend/dt),Ka=K-(int)(tav/dt),na=0;float*ts=calloc(nj,4),*tr=calloc(nj,4),*pw=calloc(nj,4),*pa=calloc(nj,4);const float cp=1200;
 for(int s=0;s<K;s++){
  // teplota nasávaného vzduchu a výkon
  for(int j=0;j<nj;j++){double a=0,b=0;for(int i=0;i<nt;i++)if(tv[i].skup==j&&tv[i].typ==1){int n=tv[i].c;if(S[n])n-=st[tv[i].osa];a+=fabsf(tv[i].v)*T[n];b+=fabsf(tv[i].v);}tr[j]=b?a/b:24;float w=J[j].Pmax*fminf(1,fmaxf(0,(tr[j]-J[j].tset+.6f)/1.2f));pw[j]+=(w-pw[j])*fminf(1,dt/20);ts[j]=tr[j]-pw[j]/(cp*J[j].Q);if(ts[j]<9)ts[j]=9;}
  // vířivost
  #pragma omp parallel for schedule(static)
  for(int k=1;k<nz-1;k++)for(int j=1;j<ny-1;j++)for(int i=1;i<nx-1;i++){int n=I(i,j,k);if(S[n]){nu[n]=0;continue;}float r=0;for(int a=0;a<3;a++){float e=(U[a][n+st[a]]-U[a][n])/h;r+=2*e*e;}
    float g[3][3];for(int a=0;a<3;a++)for(int b=0;b<3;b++)if(a!=b)g[a][b]=(U[a][n+st[b]]+U[a][n+st[b]+st[a]]-U[a][n-st[b]]-U[a][n-st[b]+st[a]])*.25f/h;
    float x=g[0][1]+g[1][0],y=g[0][2]+g[2][0],z=g[1][2]+g[2][1];r+=x*x+y*y+z*z;nu[n]=3e-5f+.0256f*h*h*sqrtf(r);}
  // hybnost: přenos s omezovačem, vazkost, vztlak
  #pragma omp parallel for schedule(static)
  for(int k=2;k<nz-2;k++)for(int j=2;j<ny-2;j++)for(int i=2;i<nx-2;i++){int n=I(i,j,k);for(int a=0;a<3;a++){if(!F[a][n]){W[a][n]=U[a][n];continue;}const float*u=U[a];float u0=u[n],r=0;int sa=st[a];
    for(int b=0;b<3;b++){int sb=st[b];float vm=.5f*(U[b][n]+U[b][n-sa]),vp=.5f*(U[b][n+sb]+U[b][n+sb-sa]);if(a==b){vm=.5f*(u[n]+u[n-sb]);vp=.5f*(u[n]+u[n+sb]);}
      float dm=u0-u[n-sb],dp=u[n+sb]-u0,fm,fp;fm=vm>0?vm*(u[n-sb]+.5f*lim(dm,u[n-sb]-u[n-2*sb])):vm*(u0-.5f*lim(dm,dp));fp=vp>0?vp*(u0+.5f*lim(dm,dp)):vp*(u[n+sb]-.5f*lim(dp,u[n+2*sb]-u[n+sb]));
      float nn=.5f*(nu[n]+nu[n-sa]);r+=-(fp-fm)/h+u0*(vp-vm)/h+nn*(dp-dm)/(h*h);}
    if(a==1)r+=9.81f/298*(.5f*(T[n]+T[n-sa])-25);W[a][n]=u0+dt*r;}}
  for(int i=0;i<nt;i++)if(tv[i].typ==0){int o=st[tv[i].osa],z=tv[i].v>0?1:-1;int n=tv[i].c+z*o;if(F[tv[i].osa][n])W[tv[i].osa][n]+=dt*tv[i].f*z;}
  for(int a=0;a<3;a++){float*t=U[a];U[a]=W[a];W[a]=t;}
  // tlak
  float al_=h/dt;
  #pragma omp parallel for
  for(int n=0;n<N-sz;n++)d[n]=S[n]?0:(U[0][n+1]-U[0][n]+U[1][n+sy]-U[1][n]+U[2][n+sz]-U[2][n])*al_;
  int it=s<100?80:14;for(int q_=0;q_<it*2;q_++){
   #pragma omp parallel for schedule(static)
   for(int k=1;k<nz-1;k++)for(int j=1;j<ny-1;j++)for(int i=1+((j+k+q_)&1);i<nx-1;i+=2){int n=I(i,j,k);if(D[n]==0)continue;float r=F[0][n]*p[n-1]+F[0][n+1]*p[n+1]+F[1][n]*p[n-sy]+F[1][n+sy]*p[n+sy]+F[2][n]*p[n-sz]+F[2][n+sz]*p[n+sz]-d[n];p[n]+=1.75f*(r*D[n]-p[n]);}}
  float b_=dt/h;
  #pragma omp parallel for
  for(int n=sz;n<N;n++)for(int a=0;a<3;a++)if(F[a][n])U[a][n]-=b_*(p[n]-p[n-st[a]]);
  // teplota: toky stěnami buněk
  #pragma omp parallel for schedule(static)
  for(int k=1;k<nz-1;k++)for(int j=1;j<ny-1;j++)for(int i=1;i<nx-1;i++){int n=I(i,j,k);if(S[n])continue;float t0=T[n],r=0,di=0;int ss=0;for(int b=0;b<3;b++){int o=st[b];
      for(int z=0;z<2;z++){int g=n+z*o,e=z?n+o:n-o;float w=U[b][g]*(z?1:-1);   // w>0: ven z buňky
        if(!F[b][g]){ss++;continue;}di+=w;float t1=T[e],dd=(nu[n]+nu[e])*.5f/.8f;r+=dd*(t1-t0)/(h*h);
        int e2=z?n+2*o:n-2*o,m=z?n-o:n+o;float bm=S[m]?0:t0-T[m],be=(e2<0||e2>=N||S[e2])?0:T[e2]-t1;r-=w/h*(w>0?.5f*lim(bm,t1-t0):t1-t0-.5f*lim(t1-t0,be));}}
      r+=ss*3.5f/(cp*h)*(Tw[n]-t0)+q[n];T2[n]=t0+dt*r;}
  for(int i=0;i<nt;i++)if(tv[i].typ==0){int n=tv[i].c;if(S[n])n-=st[tv[i].osa];T2[n]+=dt*fabsf(tv[i].v)/h*(ts[tv[i].skup]-T[n]);}
  {float*t=T;T=T2;T2=t;}
  if(s>=Ka){na++;for(int j=0;j<nj;j++)pa[j]+=pw[j];
   #pragma omp parallel for
   for(int n=0;n<N-sz;n++)if(!S[n]){A[0][n]+=T[n];for(int a=0;a<3;a++)A[a+1][n]+=.5f*(U[a][n]+U[a][n+st[a]]);}}
  if(s%(K/8)==0||s==K-1){double t=0,m=0,dm=0;int q_=0;for(int n=sz;n<N-sz;n++)if(!S[n]){t+=T[n];q_++;for(int a=0;a<3;a++)if(fabsf(U[a][n])>m)m=fabsf(U[a][n]);float e=fabsf(U[0][n+1]-U[0][n]+U[1][n+sy]-U[1][n]+U[2][n+sz]-U[2][n])/h;if(e>dm)dm=e;}printf("t %.0f T %.2f umax %.2f div %.3f",s*dt,t/q_,m,dm);for(int j=0;j<nj;j++)printf(" | %d: nasava %.1f fouka %.1f vykon %.0f",j,tr[j],ts[j],pw[j]);puts("");fflush(stdout);if(!(m<50))return 2;}
 }
 f=fopen(v[2],"wb");for(int a=0;a<4;a++){for(int n=0;n<N;n++)A[a][n]/=na;fwrite(A[a],4,N,f);}for(int j=0;j<nj;j++){pa[j]/=na;}fwrite(pa,4,nj,f);fclose(f);return 0;}
