// Efeitos 3D de verdade (luz, volume, profundidade) por cima ou por trás do 2D.
// Coordenada igual à do 2D: 1 unidade = 1 pixel em z=0, y para baixo na chamada.
let gl3, cam3;
const RUIDO = `
float h(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
float n(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n(p);p*=2.03;a*=.5;}return s;}`;

function iniciar3d() {
  gl3 = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true });
  gl3.setSize(W, H, false);
  gl3.toneMapping = THREE.ACESFilmicToneMapping;
  const d = 2000;
  cam3 = new THREE.PerspectiveCamera(2 * Math.atan(H / 2 / d) * 180 / Math.PI, W / H, 10, 8000);
  cam3.position.z = d;
}

// Desenha uma cena 3D no canvas 2D, no ponto da pilha em que for chamada.
function mostra3d(cena) {
  gl3.render(cena, cam3);
  c.drawImage(gl3.domElement, 0, 0, W, H);
}
const ponto = (x, y, z = 0) => new THREE.Vector3(x - W / 2, H / 2 - y, z);

function bola(cor1, cor2, brilho) {
  return new THREE.Mesh(new THREE.IcosahedronGeometry(1, 24), new THREE.ShaderMaterial({
    transparent: true,
    uniforms: { t: { value: 0 }, some: { value: 0 }, semente: { value: 0 }, a: { value: new THREE.Color(cor1) }, b: { value: new THREE.Color(cor2) }, brilho: { value: brilho } },
    vertexShader: `uniform float t,semente;varying float v;varying vec3 nn,pp;${RUIDO}
      void main(){vec3 q=position*1.7+vec3(semente,-t*1.4,semente);v=fbm(q);pp=q;
      nn=normalMatrix*normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position*(.62+v*.85),1.);}`,
    fragmentShader: `uniform float t,some,brilho;uniform vec3 a,b;varying float v;varying vec3 nn,pp;${RUIDO}
      void main(){float d=fbm(pp*2.6);if(d<some*.95)discard;
      float luz=.35+.65*max(0.,dot(normalize(nn),normalize(vec3(-.4,.8,.6))));
      float q=smoothstep(.38,.72,v*.5+d*.5);
      vec3 cor=mix(b*luz,a*brilho,q);
      gl_FragColor=vec4(cor,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`,
  }));
}

// Explosão: bola de fogo, fumaça, anel de choque e estilhaços. ini = instante do estouro.
function explosao({ x, y, ini, raio = 300 }) {
  const cena = new THREE.Scene(), centro = ponto(x, y);
  const bolas = [], pedras = [];
  for (let i = 0; i < 14; i++) {
    const fumaca = i >= 7, m = bola(fumaca ? "#6b5a55" : "#ffae2b", fumaca ? "#241f22" : "#c42603", fumaca ? 1 : 1.9);
    m.material.uniforms.semente.value = i * 7.3;
    m.userData = { fumaca, a: sorte(i) * 6.28, r: sorte(i + 50), z: sorte(i + 90) - 0.5, tam: 0.45 + sorte(i + 20) * 0.35 };
    bolas.push(m); cena.add(m);
  }
  const anel = new THREE.Mesh(new THREE.TorusGeometry(1, 0.035, 12, 90), new THREE.MeshBasicMaterial({ color: "#ffe2a0", transparent: true }));
  anel.position.copy(centro); anel.rotation.x = 1.15; cena.add(anel);
  const mat = new THREE.MeshStandardMaterial({ color: "#6d5a50", roughness: 0.75, flatShading: true });
  for (let i = 0; i < 45; i++) {
    const m = new THREE.Mesh(new THREE.DodecahedronGeometry(raio * (0.03 + 0.07 * sorte(i + 7)), 0), mat);
    const a = sorte(i) * 6.28, v = raio * (2 + sorte(i + 3) * 4);
    m.userData = { v: new THREE.Vector3(Math.cos(a) * v, Math.abs(Math.sin(a)) * v + raio, (sorte(i + 5) - 0.3) * v), g: sorte(i + 11) * 12 };
    pedras.push(m); cena.add(m);
  }
  const fogo = new THREE.PointLight("#ff8a2a", 1, 0, 0); fogo.position.copy(centro).add(new THREE.Vector3(0, 0, 200)); cena.add(fogo);
  const sol = new THREE.DirectionalLight("#fff", 1.6); sol.position.set(-1, 2, 2); cena.add(sol, new THREE.AmbientLight("#8899bb", 0.7));

  return {
    ini, x, y, raio,
    forca: t => t < ini ? 0 : Math.exp(-(t - ini) * 3.2), // use em clarao() e no tremor da câmera
    desenha(t) {
      const s = t - ini;
      if (s < 0 || s > 3) return;
      const cresce = 1 - Math.exp(-s * 9);
      for (const m of bolas) {
        const u = m.userData, k = raio * (u.fumaca ? 0.75 : 0.5) * cresce * u.r;
        m.position.copy(centro).add(new THREE.Vector3(Math.cos(u.a) * k, Math.sin(u.a) * k * 0.8 + (u.fumaca ? s * raio * 0.55 : 0), u.z * raio * 0.6 - (u.fumaca ? raio * 0.5 : 0)));
        m.scale.setScalar(Math.max(0.01, raio * u.tam * cresce * (u.fumaca ? 1.1 + s * 0.35 : 1)));
        m.rotation.y = u.a + s * 0.6;
        m.material.uniforms.t.value = s;
        m.material.uniforms.some.value = u.fumaca ? suave(s, 0.8, 2.8) : suave(s, 0.25, 1.1);
        m.visible = u.fumaca ? s < 2.8 : s < 1.1;
      }
      anel.scale.setScalar(raio * 3.4 * (1 - Math.exp(-s * 5)) + 1);
      anel.material.opacity = 1 - suave(s, 0.1, 0.6);
      for (const m of pedras) {
        const v = m.userData.v;
        m.position.set(centro.x + v.x * s, centro.y + v.y * s - raio * 4.5 * s * s, centro.z + v.z * s);
        m.rotation.set(m.userData.g * s, m.userData.g * s * 0.7, 0);
      }
      fogo.intensity = 6 * this.forca(t);
      mostra3d(cena);
    },
  };
}

// Brasas, poeira ou neve no ar, com profundidade. sobe > 0 sobe, < 0 cai.
function particulas({ n = 120, cor = "#ffb14a", tam = 7, sobe = 120 }) {
  const cena = new THREE.Scene(), ps = [];
  const geo = new THREE.OctahedronGeometry(tam, 0), mat = new THREE.MeshStandardMaterial({ color: cor, emissive: cor, emissiveIntensity: 0.6 });
  cena.add(new THREE.DirectionalLight("#fff", 2));
  for (let i = 0; i < n; i++) { const m = new THREE.Mesh(geo, mat); ps.push(m); cena.add(m); }
  return { desenha(t) {
    ps.forEach((m, i) => {
      const z = -900 + sorte(i) * 2100, alt = H * 1.5, vai = sorte(i + 2) * alt + t * sobe * (0.5 + sorte(i + 4));
      m.position.set((sorte(i + 1) - 0.5) * W * 1.5 + Math.sin(t + i) * 40, ((vai % alt) + alt) % alt - alt / 2, z);
      m.rotation.set(t * 2 + i, t + i, 0);
    });
    mostra3d(cena);
  } };
}
