"""Recorta uma figura de uma página da apostila.

Uso:  python tools/crop_fig.py PAGINA_PDF X0 Y0 X1 Y1 NOME [DPI]
  PAGINA_PDF  número da página no PDF (1..216), o mesmo que a ferramenta Read mostra
  X0 Y0 X1 Y1 canto superior esquerdo e inferior direito, como FRAÇÃO da página (0 a 1)
  NOME        arquivo de saída: figuras/NOME.png     (ex.: f1-3)
  DPI         resolução (padrão 170)
Depois, abra o PNG com a ferramenta Read para conferir o recorte.
"""
import os, subprocess, sys
SRC = os.environ.get("APOSTILA_PDF", r"C:\Users\luanx\AppData\Local\Temp\claude\s\605637821300\scratchpad\src\apostila.pdf")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) < 7:
    print(__doc__); sys.exit(2)
pg = int(sys.argv[1]); x0, y0, x1, y1 = map(float, sys.argv[2:6]); name = sys.argv[6]
dpi = int(sys.argv[7]) if len(sys.argv) > 7 else 170
W = round(595.276 / 72 * dpi); H = round(841.89 / 72 * dpi)
px, py, pw, ph = round(x0 * W), round(y0 * H), round((x1 - x0) * W), round((y1 - y0) * H)
out = os.path.join(ROOT, "figuras", name)
os.makedirs(os.path.join(ROOT, "figuras"), exist_ok=True)
subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(pg), "-l", str(pg), "-x", str(px), "-y", str(py),
                "-W", str(pw), "-H", str(ph), "-png", "-singlefile", SRC, out], check=True)
print("figuras/%s.png  (%dx%d px)" % (name, pw, ph))
