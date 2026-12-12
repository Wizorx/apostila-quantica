"""Abre cada página do _book num Edge headless (desktop e celular) e confere KaTeX e overflow."""
import json, os, shutil, socket, subprocess, sys, tempfile, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
EXPR = r"""(function(){
 if (document.readyState!=='complete' || performance.now()<9000) return '';
 var r={errs:[],raw:document.querySelectorAll('span.math:not(.math-rendered)').length,pageOverflow:document.documentElement.scrollWidth>window.innerWidth+1,wide:[],n:document.querySelectorAll('.math-rendered').length};
 document.querySelectorAll('.katex-error').forEach(function(e){r.errs.push((e.getAttribute('title')||'')+' || '+e.textContent.slice(0,80));});
 var main=document.querySelector('main')||document.body, mr=main.getBoundingClientRect();
 document.querySelectorAll('.katex-display').forEach(function(d){ if(d.closest('.step')) return; var b=d.getBoundingClientRect(); if(b.width && b.right>mr.right+1) r.wide.push(d.textContent.slice(0,50)); });
 document.querySelectorAll('img').forEach(function(i){ if(i.complete && i.naturalWidth===0) r.errs.push('imagem quebrada: '+i.src.slice(-40)); });
 return JSON.stringify(r);})()"""
pages = sorted(glob.glob(os.path.join(ROOT, "_book", "*.html")))
bad = 0
for width, tag in [(1200, "desktop"), (390, "celular")]:
    for pg in pages:
        so = socket.socket(); so.bind(("127.0.0.1", 0)); port = so.getsockname()[1]; so.close()
        prof = os.path.join(tempfile.gettempdir(), "mq_chk", "_bprof_%d" % port)
        edge = subprocess.Popen([EDGE, "--headless", "--disable-gpu", "--no-sandbox", f"--window-size={width},900",
                                 f"--remote-debugging-port={port}", f"--user-data-dir={prof}", "file:///" + pg.replace("\\", "/")],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            p = subprocess.run(["node", os.path.join(ROOT, "tools", "cdp_read.js"), str(port), EXPR, "150"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=200)
        finally:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(edge.pid)], capture_output=True)
            shutil.rmtree(prof, ignore_errors=True)
        out = p.stdout.strip()
        if not out:
            print(tag, os.path.basename(pg), "sem relatório", p.stderr.strip()[:100]); bad += 1; continue
        r = json.loads(out)
        flag = r["errs"] or r["raw"] or r["pageOverflow"] or r["wide"]
        bad += 1 if flag else 0
        print(f"{tag:8s} {os.path.basename(pg):14s} fórmulas={r['n']:5d} erros={len(r['errs'])} sem_render={r['raw']} página_vaza={r['pageOverflow']} além_da_coluna={len(r['wide'])}")
        for e in r["errs"][:8]: print("    erro:", e)
        for e in r["wide"][:5]: print("    além:", e)
print("PROBLEMAS:", bad)
