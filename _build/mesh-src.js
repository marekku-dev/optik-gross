import { ShaderMount, staticMeshGradientFragmentShader, getShaderColorFromString, defaultPatternSizing, ShaderFitOptions } from '@paper-design/shaders';
const P = {
  hero:  {colors:['#DCE6F0','#9FB7DC','#EEF2F6','#C3D3E8','#EECCB7','#A9BEDD'], positions:11, waveX:.35, waveY:.25, mixing:.9},
  cool:  {colors:['#D3DEEA','#A9BEDD','#D3DEEA','#F2E7D6','#C3D2E6'], positions:17, waveX:.3, waveY:.4, mixing:.95},
  cool2: {colors:['#D3DEEA','#F0D9C8','#D3DEEA','#A9BEDD','#D9E2EC'], positions:63, waveX:.25, waveY:.35, mixing:.95},
  warm:  {colors:['#F5E4D0','#EECCB7','#F9E7D7','#E8C2AA','#F5E4D0'], positions:28, waveX:.3, waveY:.3, mixing:.95},
  cta:   {colors:['#F5E4D0','#EECCB7','#F9E7D7','#DC9B82','#EECCB7'], positions:81, waveX:.3, waveY:.2, mixing:.9},
};
const TARGETS = [['.h-hero','hero'],['.statement','cool'],['.statement ~ .statement','cool2'],['#produkte','warm'],['.h-mode','warm'],['.cta','cta']];
function mount(el, name){
  const p = P[name];
  let layer = el.querySelector(':scope > .mesh');
  if (layer) layer.remove();
  layer = document.createElement('div'); layer.className = 'mesh mesh-' + name; layer.setAttribute('aria-hidden','true');
  el.prepend(layer);
  const cols = p.colors.map(getShaderColorFromString);
  new ShaderMount(layer, staticMeshGradientFragmentShader, {
    u_colors: cols, u_colorsCount: cols.length, u_positions: p.positions,
    u_waveX: p.waveX, u_waveXShift: .3, u_waveY: p.waveY, u_waveYShift: .6,
    u_mixing: p.mixing, u_grainMixer: 0, u_grainOverlay: .06,
    ...Object.fromEntries(Object.entries({...defaultPatternSizing, fit:'cover', scale:1}).map(([k,v]) => ['u_'+k, k==='fit'?ShaderFitOptions[v]:v]))
  }, undefined, 0, 0, 1, 1920*1080);
}
try {
  const c = document.createElement('canvas');
  if (!(c.getContext('webgl2'))) throw 0;
  for (const [sel, name] of TARGETS) document.querySelectorAll(sel).forEach(el => mount(el, name));
  document.documentElement.classList.add('has-mesh');
} catch (e) {}
