KT='RetailVista_Knowledge_Transfer.html'
BO='RetailVista_Business_Outcomes.html'
def rd(p): return open(p,encoding='utf-8').read()
def wr(p,s): open(p,'w',encoding='utf-8').write(s)
def repl(s,old,new,label):
    n=s.count(old); print(f'  [{label}] anchor {n}x')
    return s.replace(old,new,1) if n else s

xnav_css = """  .xnav{background:#16273d;color:#cdd9ea;text-align:center;padding:11px 16px;font-size:13.5px;border-bottom:3px solid #2E8B8B}
  .xnav a{color:#7FB3A6;font-weight:600}.xnav .here{color:#fff;font-weight:700}
  .shot{display:block;width:100%;max-width:1006px;margin:12px auto 6px;border:1px solid var(--line);border-radius:9px;box-shadow:0 2px 8px rgba(31,58,95,.14)}
  .cap{text-align:center;font-size:12px;color:var(--muted);margin:0 0 6px}
</style>"""

kt=rd(KT)
kt=repl(kt,'</style>',xnav_css,'KT css')
kt=repl(kt,'</header>','''</header>
<div class="xnav"><strong>RetailVista&nbsp;docs:</strong>
  <a href="RetailVista_Business_Outcomes.html">Business Outcomes</a> &nbsp;&middot;&nbsp;
  <span class="here">Knowledge Transfer (this page)</span> &nbsp;&middot;&nbsp;
  <a href="README.md">README</a>
</div>''','KT nav')
imgs={
 '<h3>Page 1 · Executive Overview</h3>':'page1_overview',
 '<h3>Page 2 · Sales Trends &amp; Targets</h3>':'page2_trends',
 '<h3>Page 3 · Product &amp; Category</h3>':'page3_product',
 '<h3>Page 4 · Customer Insights</h3>':'page4_customer',
 '<h3>Page 5 · What-If Scenario Planner</h3>':'page5_scenario',
 '<h3>Page 6 · Insights &amp; Narrative</h3>':'page6_insights',
}
for h3,img in imgs.items():
    block=h3+'\n  <img class="shot" src="assets/'+img+'.png" alt="Layout preview">\n  <p class="cap">Layout preview — real arrangement &amp; visual types (colours are the preview tool’s coding, not the report theme).</p>'
    kt=repl(kt,h3,block,'KT img '+img)
lead='Below: every visual, its type, what it shows, and the field bindings.</p>'
kt=repl(kt,lead,lead+'\n  <div class="note"><strong>About the images:</strong> these are <em>layout previews</em> from the pbi-cli preview server, showing each page’s real arrangement and visual types. Actual rendered colours/data appear in Power BI Desktop.</div>','KT note')
wr(KT,kt)

bo=rd(BO)
bo=repl(bo,'</style>',xnav_css,'BO css')
bo=repl(bo,'</header>','''</header>
<div class="xnav"><strong>RetailVista&nbsp;docs:</strong>
  <span class="here">Business Outcomes (this page)</span> &nbsp;&middot;&nbsp;
  <a href="RetailVista_Knowledge_Transfer.html">Knowledge Transfer</a> &nbsp;&middot;&nbsp;
  <a href="README.md">README</a>
</div>''','BO nav')
wr(BO,bo)
print('done')
