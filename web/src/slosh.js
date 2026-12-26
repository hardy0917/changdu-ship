// 大模型裡的燃料槽：轉動視角或拆開時，液面會跟著歪一邊、慢慢晃回來。
import * as THREE from 'three'
const LEVEL = { P_lox: .66, P_ch4: .66, P_lh2: .66, P_h2: .62, K03_h2: .74, D05_water: .9 }
export class Slosh {
  constructor(stage, reduce) { this.stage = stage; this.off = reduce; this.U = { tilt: { value: new THREE.Vector2() }, amp: { value: 0 }, t: { value: 0 } }; this.v = new THREE.Vector2(); this.th = null }
  add(o) {
    if (o.slosh === o.objs.length) return; o.slosh = o.objs.length; for (const q of o.objs) for (const m of q.meshes) { const lv = LEVEL[m.material.name]; if (lv == null || m.userData.liq || m.isInstancedMesh) continue; m.userData.liq = true; m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox.clone().applyMatrix4(m.matrix), c = b.getCenter(new THREE.Vector3()), M = m.material.clone(); M.name = m.material.name; M.userData = { ...m.material.userData }; M.side = THREE.DoubleSide
      const U = { ...this.U, bc: { value: c.applyMatrix4(m.matrix.clone().invert()) }, hh: { value: (b.max.y - b.min.y) * (lv - .5) }, sz: { value: (b.max.y - b.min.y) / 2 } }, base = m.material.onBeforeCompile
      M.onBeforeCompile = (s, r) => { base?.call(m.material, s, r); Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp,vCc; uniform vec3 bc;').replace('#include <project_vertex>', '#include <project_vertex>\nvWp=(modelMatrix*vec4(transformed,1.)).xyz; vCc=(modelMatrix*vec4(bc,1.)).xyz;')
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp,vCc; uniform vec2 tilt; uniform float hh,sz,amp,t;').replace('#include <clipping_planes_fragment>', `vec3 dq=(vWp-vCc)/sz; float lvl=hh/sz+dot(tilt,dq.xz)+amp*(sin(dq.x*5.+t*4.1)+sin(dq.z*6.3-t*3.3)+sin((dq.x+dq.z)*9.+t*6.))*.012; if(dq.y>lvl) discard; bool top=!gl_FrontFacing;`)
          .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\nif(top) normal=normalize((viewMatrix*vec4(-tilt.x-amp*.12*cos(dq.x*5.+t*4.1),1.,-tilt.y-amp*.12*cos(dq.z*6.3-t*3.3),0.)).xyz);`).replace('#include <opaque_fragment>', `if(top){ diffuseColor.a=min(1.,diffuseColor.a+.25); outgoingLight*=1.18; } else outgoingLight+=vec3(.25,.3,.34)*smoothstep(.035,0.,lvl-dq.y);\n#include <opaque_fragment>`) }
      M.customProgramCacheKey = () => 'slosh' + m.material_key; m.material_key = m.material.customProgramCacheKey?.() ?? ''; m.material = M; m.castShadow = false }
  }
  /** 視角轉多快，液面就被甩多歪 */
  tick(dt, ex = 0) {
    if (this.off) return; const s = this.stage, d = s.cam.position.clone().sub(s.ctl.target), th = Math.atan2(d.x, d.z), ph = Math.atan2(d.y, Math.hypot(d.x, d.z)); let a = this.th == null ? 0 : th - this.th, b = this.ph == null ? 0 : ph - this.ph; this.th = th; this.ph = ph; if (a > Math.PI) a -= 2 * Math.PI; if (a < -Math.PI) a += 2 * Math.PI; if (Math.abs(a) > .4) a = 0; if (Math.abs(b) > .4) b = 0
    const T = this.U.tilt.value, V = this.v, k = 2.6; V.x += Math.cos(th) * a * k + Math.sin(th) * b * k + ex * dt * 6; V.y += -Math.sin(th) * a * k + Math.cos(th) * b * k; V.addScaledVector(T, -dt * 16).multiplyScalar(Math.exp(-dt * 1.15)); T.addScaledVector(V, dt); const l = T.length(); if (l > .55) T.setLength(.55); this.U.amp.value += (Math.min(1, V.length() * 1.6 + l) - this.U.amp.value) * Math.min(1, dt * 3); this.U.t.value += dt
  }
}
