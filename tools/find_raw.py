"""Procura, nas páginas renderizadas, texto visível que ainda tem LaTeX cru ($, \\comando)."""
import json, os, shutil, socket, subprocess, tempfile, glob, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
EXPR = r"""(function(){
 if (document.readyState!=='complete' || performance.now()<10000) return '';
 var out=[], seen=0;
 var w=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {acceptNode:function(n){
   var p=n.parentElement; if(!p) return NodeFilter.FILTER_REJECT;
   if(p.closest('script,style,noscript,.katex,.katex-display,.math,mjx-container,.katex-mathml')) return NodeFilter.FILTER_REJECT;
   return NodeFilter.FILTER_ACCEPT;}});
 var n; while(n=w.nextNode()){ var t=n.nodeValue; if(/\$|\\[a-zA-Z]{2,}/.test(t)){ var sec=n.parentElement.closest('section[id]'); out.push((sec?sec.id:'')+' :: '+t.replace(/\s+/g,' ').trim().slice(0,160)); } }
 return JSON.stringify(out);})()"""
pages = sorted(glob.glob(os.path.join(ROOT, "_book", "cap*.html")))
total = 0
for pg in pages:
    so = socket.socket(); so.bind(("127.0.0.1", 0)); port = so.getsockname()[1]; so.close()
    prof = os.path.join(tempfile.gettempdir(), "mq_chk", "_rprof_%d" % port)
    edge = subprocess.Popen([EDGE, "--headless", "--disable-gpu", "--no-sandbox", "--window-size=1200,900",
                             f"--remote-debugging-port={port}", f"--user-data-dir={prof}", "file:///" + pg.replace("\\", "/")],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        p = subprocess.run(["node", os.path.join(ROOT, "tools", "cdp_read.js"), str(port), EXPR, "150"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
    finally:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(edge.pid)], capture_output=True)
        shutil.rmtree(prof, ignore_errors=True)
    out = p.stdout.strip()
    if not out: print(os.path.basename(pg), "sem relatório"); continue
    items = json.loads(out); total += len(items)
    print(os.path.basename(pg), len(items))
    for it in items[: int(sys.argv[1]) if len(sys.argv) > 1 else 40]: print("   ", it)
print("TOTAL:", total)
