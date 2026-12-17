// Compara las primeras 16 entradas de la proyección ViT con el ajuste interno de Soil.
// Reproduce el prefijo normal float32 de PyTorch CPU (MT19937RNGEngine.h,
// DistributionTemplates.h y TransformationHelper.h) solo para filtrar candidatos.
// La validación usa la biblioteca real y todas las filas de control.
#include <cstdint>
#include <cmath>
#include <cstdio>
#include <algorithm>
#include <fstream>
#include <array>
#include <iostream>
#include <chrono>
using U=uint32_t;
using L=uint64_t;
constexpr int N=128;
constexpr float unit=1.0f/16777216.0f;
inline U step(U a,U i){return 1812433253u*(a^(a>>30))+i;}
inline U uniform_word(U a,U b,U c){
 U z=c^(((a&0x80000000u)|(b&0x7fffffffu))>>1)^((0u-(b&1u))&0x9908b0dfu);
 z^=z>>11; z^=(z<<7)&0x9d2c5680u; z^=(z<<15)&0xefc60000u; z^=z>>18;
 return z&0xffffffu;
}
int main(int argc,char** argv){
 if(argc!=3)return 2;
 std::ifstream target(argv[1]);float t[2][16]={};
 for(auto& row:t) for(float& v:row){if(!(target>>v))return 3;v/=0.02f;}
 // Una distancia total de hasta 0.65 desviaciones estándar por prefijo
 // permite acotar cada uno de los ocho radios, sin ajustar sobre la prueba.
 constexpr float tol=.65f;
 U lo[8],hi[8];
 for(int k=0;k<8;k++){
  float r0=std::hypot(t[0][k],t[0][k+8]),r1=std::hypot(t[1][k],t[1][k+8]);
  float a=std::max(0.f,std::min(r0,r1)-tol-.0001f),b=std::max(r0,r1)+tol+.0001f;
  lo[k]=U((1-std::exp(-a*a/2))/unit);hi[k]=U((1-std::exp(-b*b/2))/unit);
 }
 L limit=std::stoull(argv[2]);if(limit>(1ull<<32)||limit%N)return 4;
 auto start=std::chrono::steady_clock::now();
 for(L block=0;block<limit;block+=N){
  alignas(64) U a[17][N],z[N],b[16][N],ok[N];
  for(int i=0;i<N;i++){a[0][i]=z[i]=U(block+i);ok[i]=~0u;}
  for(U j=1;j<=16;j++) for(int i=0;i<N;i++) a[j][i]=z[i]=step(z[i],j);
  for(U j=17;j<=397;j++) for(int i=0;i<N;i++) z[i]=step(z[i],j);
  for(int k=0;k<16;k++){
   for(int i=0;i<N;i++){
    b[k][i]=uniform_word(a[k][i],a[k+1][i],z[i]);
    z[i]=step(z[i],398+k);
   }
   if(k<8)for(int i=0;i<N;i++)ok[i]&=U(0)-(U(b[k][i]-lo[k])<=hi[k]-lo[k]);
  }
  for(int i=0;i<N;i++)if(ok[i]){
   float ss[2]={};
   for(int k=0;k<8;k++){
    float r=std::sqrt(-2*std::log(1.f-unit*b[k][i])),phi=6.28318530718f*unit*b[k+8][i];
    float x=r*std::cos(phi),y=r*std::sin(phi);
    for(int h=0;h<2;h++){float dx=x-t[h][k],dy=y-t[h][k+8];ss[h]+=dx*dx+dy*dy;}
   }
   if(std::min(ss[0],ss[1])<=tol*tol)std::cout<<block+i<<" "<<ss[0]<<" "<<ss[1]<<std::endl;
  }
  if(((block+N)%268435456ull==0)||block+N==limit)
   std::cerr<<block+N<<" "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<std::endl;
 }
}