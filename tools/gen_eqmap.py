"""Gera eqmap.lua: as equações numeradas (\\tag{N.M}) e as figuras ("Figura N.M:") do livro.

O filtro eqrefs.lua usa esse arquivo para saber, ao processar um capítulo, quais
equações existem (inclusive as de outros capítulos) e assim criar os links de
referência cruzada. Rode de novo se mudar alguma numeração:

    python -X utf8 tools/gen_eqmap.py
"""
import glob
import os
import re

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tags = set()
figs = set()
for f in glob.glob(os.path.join(root, "secoes", "*.qmd")):
    with open(f, encoding="utf-8") as fh:
        for m in re.finditer(r"\\tag\{(\d+)\.(\d+)\}", fh.read()):
            tags.add((int(m.group(1)), int(m.group(2))))
    with open(f, encoding="utf-8") as fh:
        for m in re.finditer(r"!\[Figura (\d+)\.(\d+):", fh.read()):
            figs.add((int(m.group(1)), int(m.group(2))))

with open(os.path.join(root, "eqmap.lua"), "w", encoding="utf-8", newline="\n") as out:
    out.write("-- gerado por tools/gen_eqmap.py; não edite\nreturn {\n  eq = {\n")
    for a, b in sorted(tags):
        out.write(f'    ["{a}.{b}"] = true,\n')
    out.write("  },\n  fig = {\n")
    for a, b in sorted(figs):
        out.write(f'    ["{a}.{b}"] = true,\n')
    out.write("  },\n}\n")
print(len(tags), "equações,", len(figs), "figuras")
