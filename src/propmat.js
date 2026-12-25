// Material único de los modelos nuevos: color (alfa = zona que toma el color del lugar), relieve y ORM (emisión / rugosidad / metal).
// interior: sin sol (no hay sombras en gama baja y el sol "atravesaría" las paredes); se ilumina con el ambiente de una habitación.
import * as THREE from 'three';
export const LUZ = { value: 1 }, NOCHE = { value: 0 };
const IRR = `
#ifdef INTERIOR
 { vec3 nW = inverseTransformDirection( geometryNormal, viewMatrix ); float k = nW.y * .5 + .5; irradiance = mix( uSuelo, uTecho, k * k * ( 3. - 2. * k ) ) * ( .92 + .08 * nW.x ) * 3.14159; }
#endif`;
let chunkInt = null;
const luces = () => chunkInt || (chunkInt = THREE.ShaderChunk.lights_fragment_begin.replace(/NUM_DIR_LIGHTS > 0/g, '0 > 0').replace(/NUM_HEMI_LIGHTS > 0/g, '0 > 0').replace(/NUM_POINT_LIGHTS > 0/g, '0 > 0').replace(/(vec3 irradiance = getAmbientLightIrradiance\([^;]*;)/, '$1' + IRR));
export const SUELO = { value: new THREE.Color(.52, .47, .42) }, TECHO = { value: new THREE.Color(1.0, .97, .92) }; // luz que sube del piso y que baja del techo
// aplica la luz de interior a cualquier material estándar o Lambert
export function luzInterior(m) { const antes = m.onBeforeCompile, clave = m.customProgramCacheKey ? m.customProgramCacheKey() : ''; m.defines = { ...(m.defines || {}), INTERIOR: '' };
  m.onBeforeCompile = (s, r) => { if (antes) antes(s, r); s.uniforms.uSuelo = SUELO; s.uniforms.uTecho = TECHO; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uSuelo, uTecho;').replace('#include <lights_fragment_begin>', luces()); };
  m.customProgramCacheKey = () => clave + 'int'; return m; }
export function propMaterial(t, o = {}) {
  const base = { map: t.color, side: o.doble ? THREE.DoubleSide : THREE.FrontSide };
  const m = o.simple ? new THREE.MeshLambertMaterial(base) : new THREE.MeshStandardMaterial({ ...base, normalMap: t.normal || null, roughnessMap: t.orm || null, metalnessMap: t.orm || null, roughness: t.orm ? 1 : 0.7, metalness: t.orm ? 1 : 0 });
  if (t.normal && o.relieve) m.normalScale.setScalar(o.relieve); if (o.env) { m.envMap = o.env; m.envMapIntensity = o.envK ?? 1; }
  m.onBeforeCompile = (s) => {
    s.uniforms.uLuz = LUZ;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uLuz;')
      .replace('#include <map_fragment>', 'vec4 tx = texture2D( map, vMapUv ); float tinte = clamp( ( 1. - tx.a ) * 2., 0., 1. ); diffuseColor.rgb *= tx.rgb;')
      .replace('#include <color_fragment>', '#if defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR )\n diffuseColor.rgb *= mix( vec3( 1. ), vColor.rgb, tinte );\n#endif')
      .replace('#include <emissivemap_fragment>', '#ifdef USE_ROUGHNESSMAP\n totalEmissiveRadiance += diffuseColor.rgb * texture2D( roughnessMap, vRoughnessMapUv ).r * 1.6 * uLuz;\n#endif');
  };
  m.customProgramCacheKey = () => 'prop' + (t.orm ? 'o' : '') + (o.simple ? 's' : ''); if (o.interior) luzInterior(m); return m;
}
export function vidrioMaterial(o = {}) { const m = new THREE.MeshStandardMaterial({ vertexColors: true, transparent: true, roughness: 0.06, metalness: 0, depthWrite: false, envMapIntensity: o.env ? 1 : 1.6 }); if (o.env) m.envMap = o.env; return o.interior ? luzInterior(m) : m; }
// ambiente de habitación (cielorraso con paneles de luz, paredes claras, piso de madera) para reflejos y luz indirecta de interiores
let sala = null;
export function ambienteInterior(renderer) { if (sala) return sala; const s = new THREE.Scene(), B = (c, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide });
  const cara = (w, h, x, y, z, rx, ry, m) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); q.position.set(x, y, z); q.rotation.set(rx, ry, 0); s.add(q); };
  const P = B(0xe6e0d4, .62), H = Math.PI / 2; cara(10, 8, 0, 3, 0, H, 0, B(0xf4f2ec, .8)); cara(10, 8, 0, -1.4, 0, H, 0, B(0x8a6a48, .5)); cara(10, 4.4, 0, .8, -4, 0, 0, P); cara(10, 4.4, 0, .8, 4, 0, 0, P); cara(8, 4.4, -5, .8, 0, 0, H, P); cara(8, 4.4, 5, .8, 0, 0, H, P);
  for (const [x, z] of [[-2.6, -1.8], [2.6, -1.8], [-2.6, 1.8], [2.6, 1.8]]) cara(1.7, .7, x, 2.95, z, H, 0, B(0xfff3df, 9)); cara(2.2, 1.7, 0, 1, -3.96, 0, 0, B(0xcfe4ff, 4)); cara(1.6, 1.7, -4.96, 1, .4, 0, H, B(0xcfe4ff, 4)); cara(1.2, 2.2, 4.95, 0, 1, 0, H, B(0x5d4028, .5));
  const pm = new THREE.PMREMGenerator(renderer); sala = pm.fromScene(s, .035).texture; pm.dispose(); s.traverse(q => { if (q.isMesh) { q.geometry.dispose(); q.material.dispose(); } }); return sala; }
