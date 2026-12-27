// Exemplo: troque tudo aqui. CENA e quadro(t) são o contrato com o render.js.
const CENA = {
  duracao: 6,
  falas: [
    { quem: "ze",   ini: 0.3, fim: 1.9, texto: "Quem foi o arrombado que comeu meu pudim?" },
    { quem: "beto", ini: 2.0, fim: 3.0, texto: "Eu, porra. Tava uma delícia." },
    { quem: "ze",   ini: 3.1, fim: 4.0, texto: "Filho da puta!" },
  ],
};

let boom, brasas;
function quadro(t) {
  const alto = H > W, chao = H * (alto ? 0.7 : 0.86), e = alto ? 1.3 : 1.15;
  const xz = W * (alto ? 0.27 : 0.33), xb = W * (alto ? 0.73 : 0.67);
  boom ??= explosao({ x: W / 2, y: chao - 330 * e, ini: 3.9, raio: 270 });
  brasas ??= particulas({ n: 90 });
  const f = boom.forca(t), quemFala = falaEm(t)?.quem;
  const emoZe = t < 1.9 ? "deboche" : t < 3 ? "choque" : "raiva";
  const emoBeto = t < 3.1 ? "deboche" : t < 3.9 ? "medo" : "choque";

  camera(t, {
    x: W / 2 + (quemFala === "ze" ? -1 : quemFala === "beto" ? 1 : 0) * W * 0.05,
    y: H / 2, zoom: 1.12 + 0.04 * Math.sin(t), tremor: f * 45,
  }, () => {
    const ceu = c.createLinearGradient(0, 0, 0, chao);
    ceu.addColorStop(0, "#ffcf6b"); ceu.addColorStop(1, "#ff8d6b");
    c.fillStyle = ceu; c.fillRect(-W, -H, W * 3, H * 3);
    for (let i = 0; i < 9; i++) { // prédios
      const l = W / 5, a = 300 + sorte(i) * 420;
      c.beginPath(); c.rect(-l + i * l * 0.85, chao - a, l * 0.8, a + 10); contorno(i % 2 ? "#c4586c" : "#a94468", 7);
      c.fillStyle = "#ffe08a";
      for (let j = 0; j < 6; j++) if (sorte(i * 9 + j) > 0.4) c.fillRect(-l + i * l * 0.85 + 30 + (j % 2) * l * 0.36, chao - a + 40 + Math.floor(j / 2) * 90, 40, 50);
    }
    c.beginPath(); c.rect(-W, chao - 40, W * 3, H); contorno("#5b4a78");
    if (t > 3.9) brasas.desenha(t);
    personagem(t, { quem: "ze", x: xz, y: chao + 60, escala: e, emocao: emoZe, desde: t < 3 ? 1.9 : 3, bracos: suave(t, 3, 3.2) });
    personagem(t, { quem: "beto", x: xb + suave(t, 3.9, 4.3) * 60, y: chao + 60, escala: e, vira: -1, emocao: emoBeto, desde: t < 3.9 ? 3.1 : 3.9,
      roupa: "#46b36b", pele: "#a8693f", cabelo: "#f0c33c", bracos: suave(t, 3.9, 4.1) });
    clarao(boom.x, boom.y, W * 1.3, "#ff9a3c", f);
    boom.desenha(t);
  });
  legenda(t);
}
