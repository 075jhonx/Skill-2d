#!/usr/bin/env python3
"""python folha.py CENA.py saida.png [colunas]: um quadro pequeno do meio de cada plano, para aprovar a cena antes do render."""
import sys, os, types, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render, bpy
def main():
    cena, saida, col = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4
    kit, m = render.carrega(types.SimpleNamespace(longo=True, fps=30, voz=None, audio=None, cena=cena)); r = bpy.context.scene.render; r.resolution_percentage = 25; bpy.context.scene.cycles.samples = 4; r.image_settings.file_format = "PNG"
    with tempfile.TemporaryDirectory() as d:
        ts = [t for p in m.PLANOS for t in ((p["ini"] + (p["fim"] - p["ini"]) * .55),)]
        for i, t in enumerate(ts): m.quadro(t); kit.fecha_quadro(); r.filepath = f"{d}/{i:03d}.png"; bpy.ops.render.render(write_still=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/%03d.png", "-frames:v", "1", "-vf", f"hue=s=1.12,tile={col}x{-(-len(ts) // col)}", saida], check=True)
    print("DURACAO", m.DURACAO, "planos", len(m.PLANOS), "falas", len(m.FALAS))
if __name__ == "__main__": main()
