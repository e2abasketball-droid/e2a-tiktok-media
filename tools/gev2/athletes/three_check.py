"""Real three.js check of the A4 files: poses the GLBs with frames of baked animations exactly like SkinnedAthlete.tsx (world quaternions
relative to the rest pose, hips position, corrective morphs), applies kits and one finish from materials.json, takes a screenshot with
headless Chrome from a local server (127.0.0.1 only).

  python3 tools/gev2/athletes/three_check.py out.png [finish] [lod1] [close]
"""
import functools
import http.server
import json
import math
import os
import subprocess
import sys
import threading
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import anim as AN

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
A4 = os.path.join(ROOT, 'template/public/gev2/athletes')
H = {'base': 1.88, 'escolta': 1.96, 'alero': 2.02, 'ala-pivot': 2.07, 'pivot': 2.13}
SCENE = [('alero', 'white', 'c3', 'zo-main', 'X1', 426, -1.55, 18), ('base', 'navy', 'c1', 'hammer-a-skip-ss', 'O4', 68, -.45, 40), ('pivot', 'black', 'c5', 'spain-a-roll-ss', 'O5', 202, .55, -15), ('ala-pivot', 'white', 'c4', 'spain-a-roll-ss', 'O1', 60, 1.65, 150)]
PAGE = r'''<!doctype html><body style="margin:0;background:#777"><script type="importmap">{"imports":{"three":"/template/node_modules/three/build/three.module.js","three/addons/":"/template/node_modules/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
window.addEventListener('unhandledrejection',e=>fetch('/err?'+encodeURIComponent(String(e.reason&&e.reason.stack||e.reason)),{method:'POST'}));window.addEventListener('error',e=>fetch('/err?'+encodeURIComponent(e.message),{method:'POST'}));
const D=__DATA__, W=1280, HH=800, B='/template/public/gev2/athletes/';
const M=await (await fetch(B+'materials.json')).json();
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,HH);r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=0.95;document.body.appendChild(r.domElement);
const s=new THREE.Scene();s.background=new THREE.Color('#6b6e73');s.environment=new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(),0.03).texture;s.environmentIntensity=0.5;
const k=new THREE.DirectionalLight('#fff4e6',2.4);k.position.set(2.5,5,4);k.castShadow=true;k.shadow.mapSize.set(4096,4096);k.shadow.bias=-0.0003;k.shadow.normalBias=0.008;Object.assign(k.shadow.camera,{left:-3,right:3,top:3,bottom:-2});s.add(k);
const b=new THREE.DirectionalLight('#dfe8ff',1.4);b.position.set(-3,4,-4);s.add(b);
const f=new THREE.Mesh(new THREE.PlaneGeometry(30,30),new THREE.MeshStandardMaterial({color:'#8b8d90',roughness:.9}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;s.add(f);
const c=new THREE.PerspectiveCamera(24,W/HH,.1,50);c.position.set(...D.cam[0]);c.lookAt(...D.cam[1]);
const TL=new THREE.TextureLoader(),L=new GLTFLoader();
const tex=async(u,srgb)=>{const t=await TL.loadAsync(B+u);t.flipY=false;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;if(srgb)t.colorSpace=THREE.SRGBColorSpace;return t};
const q3=(q)=>new THREE.Quaternion(q[0],q[2],-q[1],q[3]);           // play (z up) -> three
const log=[];
for(const a of D.athletes){
  const g=await L.loadAsync(B+'a4_'+a.profile+(D.lod||'')+'.glb'),o=g.scene,rig=a.rig,by={};
  o.updateMatrixWorld(true);o.traverse(n=>{if(n.isBone)by[n.name.replace(/\./g,'')]=n});
  const rest={},qw={};
  for(const d of rig.bones){const n=by[d.name.replace(/\./g,'')];rest[d.name]=n.getWorldQuaternion(new THREE.Quaternion())}
  rig.bones.forEach((d,i)=>{const n=by[d.name.replace(/\./g,'')];const w=q3(a.q[i]).multiply(q3(d.R).invert()).multiply(rest[d.name]);qw[d.name]=w;
    n.quaternion.copy(d.parent?qw[d.parent].clone().invert().multiply(w):w)});
  const hip=by['hips'];hip.position.set(a.hips[0]/a.sc,a.hips[2]/a.sc,-a.hips[1]/a.sc);
  const K=M.kits[a.kit],F=D.finish;
  const mats={};
  o.traverse(m=>{if(!m.isMesh)return;m.castShadow=m.receiveShadow=true;m.frustumCulled=false;const di=m.morphTargetDictionary||{};for(const n in di)m.morphTargetInfluences[di[n]]=a.morph[n]??0;mats[m.material.name]=m.material});
  for(const [n,m] of Object.entries(mats)){const S=M.materials[n];if(!S)continue;const p=S.finish[F];
    if(S.color.startsWith('kit.'))m.color.set(K[S.color.slice(4)]);
    for(const key of ['roughness','sheen','sheenRoughness','specularIntensity','clearcoat','clearcoatRoughness','aoMapIntensity'])if(p[key]!==undefined&&!(m.roughnessMap&&key==='roughness'&&n!=='E2A_skin'))m[key]=p[key];
    if(p.normalScale&&m.normalMap)m.normalScale.set(p.normalScale[0],-p.normalScale[0]*0+(-p.normalScale[0]));
    if(n==='E2A_skin')m.map=await tex('tex/skin_'+a.char+'.jpg',true);
    if(n==='E2A_jersey')m.map=await tex('tex/jersey_'+a.kit+'.jpg',true);
    if(n==='E2A_shorts')m.map=await tex('tex/shorts_'+a.kit+'.jpg',true);
    if(n==='E2A_shoe')m.map=await tex('tex/shoe_'+a.kit+'.jpg',true);
    m.needsUpdate=true}
  const G=new THREE.Group();o.position.set(-a.hips[0]/a.sc,0,a.hips[1]/a.sc);G.add(o);const T=new THREE.Group();T.add(G);G.scale.setScalar(a.sc);T.rotation.y=a.yaw;T.position.set(a.x,-a.ground,0);s.add(T);
  let t=0;o.traverse(m=>{if(m.isMesh)t+=m.geometry.index.count/3});log.push(a.profile+' tris '+t);
}
r.render(s,c);r.render(s,c);const msg='A4 '+log.join(' | ')+' | drawn '+r.info.render.triangles;r.domElement.toBlob(async bl=>{await fetch('/shot?'+encodeURIComponent(msg),{method:'POST',body:bl})},'image/png');
</script></body>'''


def main():
    out = os.path.abspath(sys.argv[1]); finish = sys.argv[2] if len(sys.argv) > 2 else 'semi'; lod = '_lod1' if 'lod1' in sys.argv else ''
    ath = []
    close = 'close' in sys.argv
    scene = SCENE if not close else [('base', 'navy', 'c1', 'zo-main', 'X1', 426, -.62, 25), ('escolta', 'white', 'c2', 'lab-lm-right-v4', 'O5', 150, 0.0, -10), ('pivot', 'navy', 'c5', 'zo-main', 'X1', 426, .66, -25)]
    cam = [[0, 1.45, 7.4], [0, 1.02, 0]] if not close else [[0, 1.62, 3.3], [0, 1.52, 0]]
    for prof, kit, ch, play, pid, fr, x, yaw in scene:
        rig = json.load(open(f'{A4}/a4-{prof}.rig.json')); p = AN.Anim.load(f'/tmp/gev2/anim/{play}.v33.anim.json').players[pid]; sc = H[prof] / 2.1
        q, hips = p.q[fr], p.hips[fr] * (sc / p.sc)
        d = AN.qrot(AN.qmul(q[0], AN.qconj(AN.Rig(f'{A4}/a4-{prof}.rig.json').R[0])), [0, -1.0, 0])
        # lowest shoe point: from the feet bones (good enough for a still)
        A = AN.Rig(f'{A4}/a4-{prof}.rig.json'); pos = [None] * len(A.names)
        for i, pa in enumerate(A.parent):
            pos[i] = hips.copy() if pa < 0 else pos[pa] + AN.qrot(q[pa], A.local[i]) * sc
        toe = min(min(pos[A.names.index(f'toe.{s}')][2], pos[A.names.index(f'foot.{s}')][2] - 0.055 * sc) for s in 'LR')
        ath.append(dict(profile=prof, kit=kit, char=ch, rig={'bones': rig['bones']}, q=q.tolist(), hips=hips.tolist(), sc=sc, morph={n: float(p.morph[i, fr]) for i, n in enumerate(p.morph_names)}, x=x,
                        yaw=math.radians(yaw) - math.atan2(d[0], -d[1]), ground=float(toe) - 0.035 * sc))
    page = PAGE.replace('__DATA__', json.dumps(dict(athletes=ath, finish=finish, lod=lod, cam=cam))).encode()

    class Hd(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path == '/':
                self.send_response(200); self.send_header('Content-Type', 'text/html'); self.end_headers(); self.wfile.write(page)
            else:
                super().do_GET()

        def log_message(self, *a):
            if len(a) > 2 and '404' in str(a[2]):
                print('404', a[1])
    done = threading.Event()

    def post(self):
        n = int(self.headers.get('Content-Length') or 0); body = self.rfile.read(n); print(urllib.parse.unquote(self.path)[:900])
        if self.path.startswith('/shot'):
            open(out, 'wb').write(body)
        self.send_response(200); self.send_header('Content-Length', '0'); self.end_headers(); done.set()
    Hd.do_POST = post
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Hd, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    ch = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
    p = subprocess.Popen([ch, '--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--window-size=1280,800', '--remote-debugging-port=0', f'http://127.0.0.1:{srv.server_port}/'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print('ok' if done.wait(100) else 'timeout'); p.terminate()


main()
