"""Testa, em cada capítulo renderizado, se toda lacuna (qselect/qinput/qlatex/qselectmath) aceita a resposta certa."""
import json, os, shutil, socket, subprocess, tempfile, glob, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
EXPR = r"""(function(){
 if (document.readyState!=='complete' || performance.now()<12000 || !window.Alpine) return '';
 if (!window.__t){
   window.__t = {n:{qselect:0,qinput:0,qlatex:0,qselectm:0}, items:[], bad:[]};
   var all = document.querySelectorAll('[x-data]');
   all.forEach(function(el,idx){
     var xd = el.getAttribute('x-data')||''; var d;
     try { d = Alpine.$data(el); } catch(e){ return; }
     var sec = el.closest('section[id]'); var where = sec?sec.id:'';
     var ctx = (el.closest('p,li,div')||el).textContent.replace(/\s+/g,' ').trim().slice(0,70);
     if (/^qselect\(/.test(xd)){
        window.__t.n.qselect++;
        var sel = el.querySelector('select'); var ok = false;
        if (sel){ for (var i=0;i<sel.options.length;i++) if (sel.options[i].text===d.correctAnswer) ok=true; }
        if(!ok) window.__t.bad.push(['qselect: opção correta ausente',where,ctx,d.correctAnswer]);
        d.answer = d.correctAnswer; window.__t.items.push([el,'qselect',where,ctx]);
     } else if (/^qinput\(/.test(xd)){
        window.__t.n.qinput++;
        var alts = d.correctAnswer.slice();
        for (var k=0;k<alts.length;k++){ d.answer=''; d.answer=alts[k]; if(!d.setIsCorrect(alts[k])) window.__t.bad.push(['qinput: alternativa recusada',where,ctx,alts[k]]); }
        d.answer=''; d.isCorrect=false; d.answer=alts[0];
        window.__t.items.push([el,'qinput',where,ctx]);
     } else if (xd==='qlatex'){
        window.__t.n.qlatex++;
        var ans; try{ ans = JSON.parse(el.dataset.answers||'[]'); }catch(e){ans=[]}
        d.draft = ans[0]; try{ d.submit(); }catch(e){ window.__t.bad.push(['qlatex: erro submit',where,ctx,String(e)]); }
        window.__t.items.push([el,'qlatex',where,ctx]);
     } else if (xd==='qselectmath'){
        window.__t.n.qselectm++;
        var nopt = el.querySelectorAll('.qselectm__option').length;
        if (!(d.correct>=0 && d.correct<nopt)) window.__t.bad.push(['qselectmath: índice correto fora',where,ctx,d.correct+'/'+nopt]);
        d.pick(d.correct); window.__t.items.push([el,'qselectmath',where,ctx]);
     }
   });
   window.__t.t0 = performance.now(); return '';
 }
 if (performance.now()-window.__t.t0 < 4000) return '';
 var bad = window.__t.bad.slice();
 window.__t.items.forEach(function(it){ var d; try{d=Alpine.$data(it[0]);}catch(e){return;}
    if(!d.isCorrect) bad.push([it[1]+': não ficou correto',it[2],it[3],'']); });
 return JSON.stringify({n:window.__t.n, bad:bad});
})()"""
pages = sorted(glob.glob(os.path.join(ROOT, "_book", "cap*.html")))
tot = 0
for pg in pages:
    so = socket.socket(); so.bind(("127.0.0.1", 0)); port = so.getsockname()[1]; so.close()
    prof = os.path.join(tempfile.gettempdir(), "mq_chk", "_wprof_%d" % port)
    edge = subprocess.Popen([EDGE, "--headless", "--disable-gpu", "--no-sandbox", "--window-size=1200,900",
                             f"--remote-debugging-port={port}", f"--user-data-dir={prof}", "file:///" + pg.replace("\\", "/")],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        p = subprocess.run(["node", os.path.join(ROOT, "tools", "cdp_read.js"), str(port), EXPR, "200"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    finally:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(edge.pid)], capture_output=True)
        shutil.rmtree(prof, ignore_errors=True)
    out = p.stdout.strip()
    if not out: print(os.path.basename(pg), "sem relatório", p.stderr[:100]); continue
    r = json.loads(out); tot += len(r["bad"])
    print(os.path.basename(pg), r["n"], "problemas:", len(r["bad"]))
    for b in r["bad"][:30]: print("   ", b)
print("TOTAL de problemas:", tot)
