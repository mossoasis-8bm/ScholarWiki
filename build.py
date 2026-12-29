from pathlib import Path as P
import json,base64
def b(p):return base64.b64encode(p.read_bytes()).decode()
s=P('src/template.html').read_text()
pdf=P('node_modules/pdfjs-dist')
l=P('node_modules/lucide-static')
names='library network messages-square settings plus sparkles arrow-up search list layout-grid star ellipsis x file-text menu cloud-upload'.split()
s=s.replace('upload-cloud','cloud-upload').replace('ICONS',json.dumps({n:(l/'icons'/(n+'.svg')).read_text() for n in names})).replace('PDFMODULE',b(pdf/'build/pdf.min.mjs')).replace('PDFWORKER',b(pdf/'build/pdf.worker.min.mjs')).replace('CMAPS',json.dumps({p.stem:b(p) for p in (pdf/'cmaps').glob('*.bcmap')}))
for path in [pdf/'LICENSE',l/'LICENSE',pdf/'cmaps/LICENSE']:
 if path.exists():s+='\n<!--'+'\n'.join(line.rstrip() for line in path.read_text().splitlines()).replace('--','- -')+'-->'
P('index.html').write_text(s)
