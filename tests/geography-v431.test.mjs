import test from 'node:test';
import assert from 'node:assert/strict';
import {generateRings,bounds} from '../world-maps-geometry-v43.mjs';
import {newMap,validate,duplicateMap} from '../world-maps-core.mjs';
const area=p=>Math.abs(p.reduce((s,a,i)=>{const b=p[(i+1)%p.length];return s+a[0]*b[1]-a[1]*b[0]},0))/2;
test('120 contours across five roughness levels are bounded, connected and varied',()=>{
 const unique=new Set();for(const roughness of [0,.25,.5,.75,1])for(let seed=1;seed<=24;seed++){
  const rings=generateRings({seed,roughness});assert.equal(rings.length,1);const p=rings[0];assert.ok(p.length>=24&&p.length<=2048);assert.ok(p.flat().every(v=>Number.isFinite(v)&&v>=-.5&&v<=.5));assert.ok(area(p)>.25&&area(p)<.85);unique.add(JSON.stringify(rings));
 }assert.equal(unique.size,120);
});
test('clusters retain the requested count, separate islands and unequal island sizes',()=>{
 for(let seed=1;seed<=12;seed++){const count=3+seed%6,rings=generateRings({seed,roughness:.5,count});assert.equal(rings.length,count);const b=rings.map(bounds);for(let i=0;i<b.length;i++)for(let j=0;j<i;j++)assert.ok(Math.abs(b[i].x-b[j].x)>=(b[i].w+b[j].w)/2-1e-4||Math.abs(b[i].y-b[j].y)>=(b[i].h+b[j].h)/2-1e-4);const a=rings.map(area);assert.ok(Math.max(...a)>Math.min(...a)*2);}
});
test('stored pre-update landmass coordinates survive validate and independent copy without regeneration',()=>{
 const m=newMap({outline:'landmass'});const old=[[-.5,0],[-.25,-.4],[.2,-.5],[.5,0],[.25,.4],[-.2,.5]];m.objects[0].rings=[old];const before=JSON.stringify(m.objects[0].rings);assert.ok(validate(m));assert.equal(JSON.stringify(m.objects[0].rings),before);assert.deepEqual(duplicateMap(m).objects[0].rings,[old]);
});
