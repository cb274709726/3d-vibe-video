/** Small, deterministic helpers for independently authored CGI. No physics guarantees. */
export function frameTime(index, fps=60) {
  if (!Number.isInteger(index)||index<0||!Number.isFinite(fps)||fps<=0) throw new RangeError("invalid frame or fps");
  return index/fps;
}
export function seededRandom(seed) {
  let state=seed>>>0;
  return ()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);
}
export const smooth=(a,b,t)=>{if(!(a<b)) throw new RangeError("a < b required"); const u=Math.min(1,Math.max(0,(t-a)/(b-a)));return u*u*(3-2*u);};
// GLSL snippet: texture coordinate derivatives estimate pixel footprint, reducing fine normal perturbation at distance.
export const detailFadeGLSL = "float detailWeight(vec2 uv, float nearFootprint, float farFootprint){float fp=max(length(dFdx(uv)),length(dFdy(uv)));return 1.0-smoothstep(nearFootprint,farFootprint,fp);}";
/** Approximate circular ripple height, anchored to the fluid surface and decaying with distance/time. */
export function radialRipple(r,t,{speed=.87,width=.18,frequency=31,decay=2.5,amplitude=.043,radius=1.128}={}) {
  if(t<0||r<0||r>=radius)return 0;
  const dr=r-t*speed, envelope=Math.exp(-t*decay)*Math.exp(-Math.pow(dr/width,2));
  return envelope*amplitude*Math.sin(frequency*dr)*(1-smooth(radius*.82,radius,r));
}

