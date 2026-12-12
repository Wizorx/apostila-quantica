"""Confere um arquivo de seção (secoes/sNN_*.qmd) antes de entregar.

Uso:  python tools/check_chunk.py secoes/s05_cap3a.qmd [--no-render]

1. Lint do texto (integrais com o diferencial no fim, \\begin{align}, etc.).
2. Monta um mini-projeto Quarto num diretório temporário, renderiza e abre o
   HTML num Edge headless para contar fórmulas que o KaTeX não entendeu
   (.katex-error), fórmulas não renderizadas e overflow horizontal da página.
Imprime um resumo; código de saída 1 se houver erro.
"""
import json, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
TMP_BASE = os.environ.get("CHUNK_TMP", os.path.join(tempfile.gettempdir(), "mq_chk"))

# ---------------------------------------------------------------- lint
INT_BAD = re.compile(
    r"\\(?:int|iint|iiint|oint)(?![a-zA-Z])"                     # \int
    r"(?:\s*[_^]\s*(?:\{(?:[^{}]|\{[^{}]*\})*\}|\\[A-Za-z]+|\S))*"  # limites
    r"(?:\s|\\,|\\!|\;|\\:|\\quad)*"                  # espaços
    r"(?:\\dd\b|\\mathrm\{d\}|\\,?\bd\^\{?[0-9]|\\mathrm\s*d\b|\bd\s*\\?(?:vec|mathbf|boldsymbol)|\bd[a-zA-Z](?![a-zA-Z]))"
)

def math_chunks(text):
    # $$...$$ e $...$ (aproximado, suficiente para o lint)
    for m in re.finditer(r"\$\$(.+?)\$\$", text, re.S):
        yield text.count("\n", 0, m.start()) + 1, m.group(1)
    t2 = re.sub(r"\$\$.+?\$\$", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    for m in re.finditer(r"(?<![\\$])\$(?!\$)(.+?)(?<![\\$])\$(?!\$)", t2):
        yield t2.count("\n", 0, m.start()) + 1, m.group(1)

def lint(text):
    msgs = []
    for line, body in math_chunks(text):
        if INT_BAD.search(body):
            msgs.append(f"linha {line}: diferencial logo depois de \\int (ponha no FIM do integrando): {body.strip()[:90]!r}")
        if re.search(r"\\begin\{align\*?\}", body):
            msgs.append(f"linha {line}: use \\begin{{aligned}} dentro de $$...$$, não align")
        if re.search(r"\\(?:label|eqref|ref|ce|bm|mathbbm|cancelto)\b", body):
            msgs.append(f"linha {line}: comando que o KaTeX não aceita: {re.search(r'\\\\(?:label|eqref|ref|ce|bm|mathbbm|cancelto)', body).group(0)}")
        if re.search(r"\\left(?![a-zA-Z])", body) and not re.search(r"\\right(?![a-zA-Z])", body):
            msgs.append(f"linha {line}: \\left sem \\right")
        if body.count("{") != body.count("}") and "\\{" not in body and "\\}" not in body and "\\left\\{" not in body:
            msgs.append(f"linha {line}: chaves desbalanceadas: {body.strip()[:70]!r}")
    # blocos ::: abertos/fechados
    depth = 0
    for i, ln in enumerate(text.splitlines(), 1):
        s = ln.strip()
        m = re.match(r"^(:{3,})\s*(\{.*\}|[\w.-]+)?\s*$", s)
        if m:
            depth += 1 if m.group(2) else -1
    if depth != 0:
        msgs.append(f"blocos ':::' desbalanceados (saldo {depth})")
    if re.search(r"^#{6}\s", text, re.M) and "pagebypage" not in text:
        msgs.append("há título nível 6 (######) fora de um .pagebypage")
    return msgs

# ---------------------------------------------------------------- render
def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__); sys.exit(2)
    chunk = os.path.abspath(args[0])
    name = os.path.splitext(os.path.basename(chunk))[0]
    text = open(chunk, encoding="utf-8").read()
    errs = lint(text)
    print(f"[lint] {len(errs)} problema(s)")
    for e in errs: print("  -", e)
    if "--no-render" in sys.argv:
        sys.exit(1 if errs else 0)

    d = os.path.join(TMP_BASE, name)
    if os.path.exists(d): shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "secoes"), exist_ok=True)
    for f in ["_extensions", "figuras"]:
        if os.path.exists(os.path.join(ROOT, f)): shutil.copytree(os.path.join(ROOT, f), os.path.join(d, f), dirs_exist_ok=True)
    for f in ["theme.scss", "_header.html", "_katex-fast.html", "_overflow.html", "_macros.qmd", "references.bib"]:
        shutil.copy(os.path.join(ROOT, f), d)
    shutil.copy(os.path.join(ROOT, "tools", "_check.html"), d)
    shutil.copy(chunk, os.path.join(d, "secoes", "chunk.qmd"))
    open(os.path.join(d, "_quarto.yml"), "w", encoding="utf-8").write(
        "project:\n  type: default\nlang: pt\nformat:\n  html:\n    theme: [cosmo, theme.scss]\n"
        "    html-math-method: katex\n    include-in-header: _header.html\n"
        "    include-after-body: [_katex-fast.html, _overflow.html, _check.html]\n"
        "    toc: true\n    number-sections: true\n    embed-resources: false\n"
        "filters:\n  - shortiquiz\n  - stepbystep\nstepbystep:\n  headers-level: 6\n")
    open(os.path.join(d, "index.qmd"), "w", encoding="utf-8").write(
        "---\ntitle: teste\n---\n\n{{< include _macros.qmd >}}\n\n# Capítulo de teste\n\n{{< include secoes/chunk.qmd >}}\n")
    r = subprocess.run(["quarto", "render", "index.qmd"], cwd=d, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    warn = [l for l in out.splitlines() if re.search(r"WARN|ERROR|error|Error", l)]
    print(f"[quarto] código {r.returncode}")
    for l in warn[:15]: print("  ", l)
    if r.returncode != 0:
        sys.exit(1)
    html = os.path.join(d, "index.html")
    import socket
    so = socket.socket(); so.bind(("127.0.0.1", 0)); port = so.getsockname()[1]; so.close()
    prof = os.path.join(TMP_BASE, "_prof_" + name)
    edge = subprocess.Popen([EDGE, "--headless", "--disable-gpu", "--no-sandbox", "--window-size=1100,900",
                             f"--remote-debugging-port={port}", f"--user-data-dir={prof}",
                             "file:///" + html.replace("\\", "/")],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        p = subprocess.run(["node", os.path.join(ROOT, "tools", "cdp_read.js"), str(port)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=150)
        cnt = subprocess.run(["node", os.path.join(ROOT, "tools", "cdp_read.js"), str(port),
                              "String(document.querySelectorAll('.math-rendered').length)", "20"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    finally:
        subprocess.run(['taskkill','/T','/F','/PID',str(edge.pid)],capture_output=True)
        shutil.rmtree(prof, ignore_errors=True)
    m = p.stdout.strip()
    if not m:
        print("[browser] não consegui ler o relatório:", p.stderr.strip()[:200])
        sys.exit(1)
    class _M:  # compat com o código abaixo
        def __init__(s, t): s.t = t
        def group(s, i): return s.t
    m = _M(m)
    import html as H
    rep = json.loads(m.group(1))
    n_math = cnt.stdout.strip()
    print(f"[browser] fórmulas renderizadas: {n_math}; com erro do KaTeX: {len(rep['katexErrors'])}; sem renderizar: {rep['rawMath']}")
    for e in rep["katexErrors"][:20]: print("  KaTeX:", e)
    print(f"[browser] página vaza para a direita: {rep['overflowPage']}; equações com rolagem interna: {rep['scrollBoxes']}; equações além da coluna: {len(rep['wideEq'])}")
    for e in rep["wideEq"][:10]: print("  além da coluna:", e)
    bad = errs or rep["katexErrors"] or rep["rawMath"] or rep["overflowPage"] or rep["wideEq"]
    print("RESULTADO:", "PROBLEMAS" if bad else "OK")
    sys.exit(1 if bad else 0)

main()
