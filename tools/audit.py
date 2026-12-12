"""Auditoria do livro: exercícios das listas (1 vez cada), equações numeradas, gates, notas de rodapé, figuras.
Uso: python -X utf8 tools/audit.py
"""
import glob, os, re, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_TXT = os.environ.get("APOSTILA_TXT", r"C:\Users\luanx\AppData\Local\Temp\claude\s\605637821300\scratchpad\txt\apostila.txt")
N_EX = {1: 8, 2: 4, 3: 8, 4: 4, 5: 12, 6: 6, 7: 5, 8: 8, 9: 7, 10: 6}
files = sorted(glob.glob(os.path.join(ROOT, "secoes", "s*.qmd")))
text = {f: open(f, encoding="utf-8").read() for f in files}
allt = "\n".join(text.values())
bad = 0

# exercícios
found = collections.defaultdict(list)
for f, t in text.items():
    for m in re.finditer(r"Lista (\d+) · Exerc[ií]cio (\d+)", t):
        found[(int(m.group(1)), int(m.group(2)))].append(os.path.basename(f))
miss = [(l, k) for l, n in N_EX.items() for k in range(1, n + 1) if (l, k) not in found]
dup = {k: v for k, v in found.items() if len(v) > 1}
print(f"exercícios: {sum(len(v) for v in found.values())} ocorrências, {len(found)} distintos de {sum(N_EX.values())}")
print("  faltando:", miss or "nenhum")
print("  repetidos:", dup or "nenhum")
bad += len(miss) + len(dup)

# gates
names = re.findall(r"\.qgate\s+name=\"?([\w-]+)\"?", allt) + re.findall(r"\{\.qgate name=([\w-]+)\}", allt)
names = re.findall(r"qgate[^}\n]*name=\"?([\w-]+)", allt)
uses = re.findall(r"gate=\"?([\w-]+)", allt)
dn = [n for n, c in collections.Counter(names).items() if c > 1]
orphan = sorted(set(uses) - set(names)); unused = sorted(set(names) - set(uses))
print(f"gates: {len(set(names))} definidos; repetidos: {dn or 'nenhum'}; usados sem definição: {orphan or 'nenhum'}; definidos sem pergunta: {unused or 'nenhum'}")
bad += len(dn) + len(orphan) + len(unused)

# notas de rodapé
fn = re.findall(r"^\[\^([^\]]+)\]:", allt, re.M)
dfn = [n for n, c in collections.Counter(fn).items() if c > 1]
print(f"notas de rodapé: {len(fn)}; repetidas: {dfn or 'nenhuma'}"); bad += len(dfn)

# equações numeradas: tags no livro x números impressos na apostila
tags = collections.defaultdict(list)
for f, t in text.items():
    for m in re.finditer(r"\\tag\{(\d+)\.(\d+)\}", t):
        tags[int(m.group(1))].append(int(m.group(2)))
src = open(SRC_TXT, encoding="latin-1").read() if os.path.exists(SRC_TXT) else ""
pdf = collections.defaultdict(set)
for m in re.finditer(r"\s{6,}\((\d)\.(\d+)\)\s*$", src, re.M):
    pdf[int(m.group(1))].add(int(m.group(2)))
for c in sorted(set(tags) | set(pdf)):
    have = set(tags[c]); want = pdf.get(c, set())
    dup_t = [n for n, k in collections.Counter(tags[c]).items() if k > 1]
    print(f"cap {c}: {len(tags[c])} \\tag (únicos {len(have)}); no PDF ~{len(want)}; faltam no livro: {sorted(want - have)[:40]}; a mais: {sorted(have - want)[:20]}; repetidas: {dup_t}")

# figuras
figs_src = set(re.findall(r"Figura (\d+\.\d+):", src))
figs_book = set(re.findall(r"Figura (\d+\.\d+):", allt))
print("figuras no PDF:", len(figs_src), "; no livro:", len(figs_book), "; faltam:", sorted(figs_src - figs_book, key=lambda s: tuple(map(int, s.split(".")))))
imgs = re.findall(r"\]\((figuras/[^)\s]+)\)", allt)
missing_img = [i for i in imgs if not os.path.exists(os.path.join(ROOT, i))]
print("imagens citadas inexistentes:", missing_img or "nenhuma")
bad += len(missing_img)
print("integrais/lint: rode tools/check_chunk.py --no-render em cada arquivo")
print("TOTAL DE PROBLEMAS ESTRUTURAIS:", bad)
