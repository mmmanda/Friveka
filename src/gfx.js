import * as THREE from 'three';
import * as TEX from './tex.js';
import { Q } from './quality.js';

const SKY_FRAG = `
uniform vec3 sunDir; uniform float time; varying vec3 vDir;
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5, s=0.; for(int i=0;i<5;i++){ s+=a*noise(p); p=p*2.03+17.1; a*=.5; } return s; }
void main(){
  vec3 d=normalize(vDir); float h=clamp(d.y,0.,1.);
  vec3 zen=vec3(.13,.36,.76), hor=vec3(.74,.86,.95);
  vec3 c=mix(hor,zen,pow(h,.5));
  float s=max(dot(d,sunDir),0.);
  c+=vec3(1.,.82,.55)*pow(s,6.)*.22 + vec3(1.,.93,.75)*pow(s,900.)*2.;
  if(d.y>0.0){
    vec2 uv=d.xz/(d.y+.12)*1.4 + vec2(time*.004,time*.0015);
    float n=fbm(uv*1.2); float cl=smoothstep(.52,.78,n);
    float lit=.78+.22*clamp(dot(normalize(vec3(d.x,.0,d.z)+vec3(0.,.4,0.)),sunDir)*.5+.5,0.,1.);
    vec3 cc=mix(vec3(.62,.67,.76),vec3(1.),lit);
    c=mix(c,cc,cl*smoothstep(0.,.18,d.y)*.92);
  }
  gl_FragColor=vec4(c,1.);
}`;
const SKY_VERT = 'varying vec3 vDir; void main(){ vDir=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }';

export function initGfx(scene, renderer, COARSE) {
  const SUN_DIR = new THREE.Vector3(0.45, 0.55, 0.3).normalize();
  const skyMat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { sunDir: { value: SUN_DIR }, time: { value: 0 } }, vertexShader: SKY_VERT, fragmentShader: SKY_FRAG });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(30000, 32, 16), skyMat); sky.renderOrder = -10; scene.add(sky);
  // luz ambiente de cielo (reflejos e iluminación indirecta)
  const envScene = new THREE.Scene(); envScene.add(new THREE.Mesh(new THREE.SphereGeometry(100, 32, 16), skyMat.clone()));
  envScene.children[0].material.side = THREE.BackSide; envScene.children[0].material.uniforms = { sunDir: { value: SUN_DIR }, time: { value: 0 } };
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(envScene, 0.02).texture; scene.environmentIntensity = 0.55; pm.dispose();
  scene.add(new THREE.HemisphereLight(0xcfe4ff, 0x7b8a5c, 0.55));
  const sun = new THREE.DirectionalLight(0xfff1d6, 2.7);
  sun.castShadow = Q.shadow > 0; sun.shadow.mapSize.set(Q.shadow || 16, Q.shadow || 16);
  Object.assign(sun.shadow.camera, { left: -230, right: 230, top: 230, bottom: -230, near: 1, far: 1200 });
  sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.5; sun.shadow.radius = Q.shadow >= 4096 ? 4 : 3;
  scene.add(sun, sun.target);
  const gt = TEX.grass(); gt.repeat.set(6500, 6500); gt.anisotropy = Q.aniso;
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(80000, 80000).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: gt, roughness: 1, metalness: 0 }));
  ground.receiveShadow = true; ground.material.depthWrite = false; ground.renderOrder = 0; scene.add(ground);
  return { sky, sun, ground, SUN_DIR, skyMat };
}
