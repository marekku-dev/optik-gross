import { ShaderMount, staticMeshGradientFragmentShader, getShaderColorFromString, defaultPatternSizing, ShaderFitOptions } from '@paper-design/shaders';
const P = {
  hero:  {w:1440,h:1100,colors:['#DCE6F0','#9FB7DC','#EEF2F6','#C3D3E8','#EECCB7','#A9BEDD'], positions:11, waveX:.35, waveY:.25, mixing:.9},
  cool:  {w:1440,h:900,colors:['#D3DEEA','#A9BEDD','#D3DEEA','#F2E7D6','#C3D2E6'], positions:17, waveX:.3, waveY:.4, mixing:.95},
  cool2: {w:1440,h:900,colors:['#D3DEEA','#F0D9C8','#D3DEEA','#A9BEDD','#D9E2EC'], positions:63, waveX:.25, waveY:.35, mixing:.95},
  warm:  {w:1440,h:1200,colors:['#F5E4D0','#EECCB7','#F9E7D7','#E8C2AA','#F5E4D0'], positions:28, waveX:.3, waveY:.3, mixing:.95},
  cta:   {w:1440,h:800,colors:['#F5E4D0','#EECCB7','#F9E7D7','#DC9B82','#EECCB7'], positions:81, waveX:.3, waveY:.2, mixing:.9},
};
for (const [n,p] of Object.entries(P)) {
  const d=document.createElement('div'); d.id=n; d.style.cssText=`width:${p.w}px;height:${p.h}px`; document.body.append(d);
  const cols=p.colors.map(getShaderColorFromString);
  new ShaderMount(d,staticMeshGradientFragmentShader,{u_colors:cols,u_colorsCount:cols.length,u_positions:p.positions,u_waveX:p.waveX,u_waveXShift:.3,u_waveY:p.waveY,u_waveYShift:.6,u_mixing:p.mixing,u_grainMixer:0,u_grainOverlay:0,
   ...Object.fromEntries(Object.entries({...defaultPatternSizing,fit:'cover'}).map(([k,v])=>['u_'+k,k==='fit'?ShaderFitOptions[v]:v]))},{preserveDrawingBuffer:true},0,0,1,1440*1200);
}
