"""George W. Bush Daily Diary v1.0, offline recovery. Python 3.8+ standard library only.
Read START-HERE.txt before use. Rebuilds go into a NEW directory, never over an existing copy.
"""
from pathlib import Path
import sys, hashlib, json, base64, csv, io, datetime, shutil, html, re
from collections import Counter

rec=Path(__file__).resolve().parent
root=rec.parent
manifest='SHA256SUMS.txt'
def require(condition,message):
    if not condition:
        raise ValueError(message)
def get(p):
    return p.read_text(encoding='utf-8')
def put(p,s):
    p.write_bytes(s.encode('utf-8'))
def js(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
def sha(b):
    return hashlib.sha256(b).hexdigest()
def sha_file(path):
    with path.open('rb') as fp:
        h=hashlib.sha256()
        for block in iter(lambda:fp.read(1024*1024),b''):
            h.update(block)
        return h.hexdigest()
def files(base):
    return sorted(p for p in base.rglob('*') if p.is_file() and p!=base/manifest and '__pycache__' not in p.parts and p.name not in ['.DS_Store','Thumbs.db','desktop.ini'])
def verify(base,only_inputs=False):
    lines=get(base/manifest).splitlines()
    checked=set()
    errors=[]
    for line in lines:
        hash_value,rel=line.split('  ',1)
        if only_inputs and not rel.startswith(('recovery/','originals/')):continue
        path=base/rel
        require(base in path.resolve().parents and rel not in checked,'Invalid manifest entry '+rel)
        if not path.is_file(): errors.append('Missing '+rel)
        elif sha_file(path)!=hash_value: errors.append('Changed '+rel)
        checked.add(rel)
    require(len([x for x in checked if x.startswith('originals/')])==513,'Incomplete source manifest')
    if not only_inputs:
        require(sum(s.startswith('pdf/') for s in checked)==606 and {'index.html','BROWSE.html','provenance.csv','CHECK.html'}<=checked,'Incomplete site manifest')
    require(not errors,'\n'.join(errors[:20])+'\nFiles needing attention: '+str(len(errors)))
    print('PASS. Verified',len(checked),'files against SHA256SUMS.txt.')
def csv_index(base,days,folders):
    buf=io.StringIO(newline='')
    w=csv.writer(buf)
    w.writerow(['Date','Record type','Source note','FOIA release','Box','Folder','NAID','Catalog','Folder PDF','PDF pages','Daily PDF','Editorial note','Related catalog record','SHA-256 of daily PDF','SHA-256 of folder PDF'])
    catalog='https://catalog.archives.gov/id/'
    for r in days:
        fr=folders[r['i']-1] if r['i'] else dict(foia='',cf='',title='',naid=6921688,url='',hash='')
        w.writerow([r['date'],r['kind'],r['source'],fr['foia'],fr['cf'],fr['title'],fr['naid'],catalog+str(fr['naid']),fr['url'],r['range'],r['filename'],r['note'],catalog+str(r['ref']) if r['ref'] else '',r.get('sha',''),fr['hash']])
    put(base/'provenance.csv','\ufeff'+buf.getvalue())
def make_plain(base,days,folders):
    esc=html.escape
    head='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>George W. Bush Daily Diary | Plain index</title>
<style>body{color:#112e4e;max-width:860px;padding:24px 6%;margin:auto;font:17px/1.55 Georgia,serif}a{color:#144e82}h1{font-size:2.25em}h2{border-bottom:2px solid #b99a60;padding-top:1.1em}article{padding:8px 0 24px;border-bottom:1px solid #ccd6e0}h3{margin-bottom:4px}p{margin:.6em 0}nav,small{font:16px/1.8 Arial,sans-serif}nav a{display:inline-block;margin-right:1em}strong{color:#885112}article:target{background:#fffae9}header{border-top:5px solid #14365a}</style>
<header id="top"><h1>George W. Bush Daily Diary</h1></header>
<p>Plain index · GWB-SCH · January 2001 to January 2009</p>
<nav><a href="index.html">Searchable site</a><a href="provenance.csv">Source notes CSV</a><a href="recovery/search.txt">Search text</a><a href="START-HERE.txt">Help</a></nav>
<p>Choose a month or use Find (Ctrl+F or Command+F) for a date such as 2001-01-20. Select and copy the line beginning with “Source”. Missing dates have no source note. Withdrawal references identify markers only. Page numbers refer to the original folder PDF.</p>'''
    output=[head]
    for year in range(2001,2010):
        output.append('<nav><b>'+str(year)+'</b> &nbsp; '+''.join('<a href="#%04d-%02d">%s</a>'%(year,n,name) for n,name in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[:1 if year==2009 else 12],1))+'</nav>')
    month=None
    for r in days:
        d=r['date']
        if month!=d[:7]:
            month=d[:7]
            output.append('<h2 id="'+month+'">'+esc(r['title'].split()[0])+' '+d[:4]+'</h2><a href="#top">All months</a>')
        if not r['i']:
            output.append('<article id="'+d+'"><h3>'+d+' · '+esc(r['title'])+'</h3><p>'+esc(r['note'])+'</p></article>')
            continue
        fr=folders[r['i']-1]
        links='<a href="originals/'+fr['file']+('#page='+str(r['pages'][0]) if r['pages'] else '')+'">Original folder</a> · NAID '+str(fr['naid'])
        if r['filename']:
            links='<a href="'+r['filename']+'">Dated PDF</a> · '+links+' · Original pages '+esc(r['range'])
        note='<p><strong>'+esc(r['note'])+'</strong></p>' if r['note'] else ''
        output.append('<article id="'+d+'"><h3>'+d+' · '+esc(r['title'])+' · '+esc(r['kind'])+'</h3>'+note+'<p>'+esc(r['source'])+'</p><small>'+links+'</small></article>')
    put(base/'BROWSE.html','\n'.join(output)+'\n</html>\n')
def viewer_files(base):
    # A browser opened on file:// can load local classic scripts without fetch or module imports.
    viewer=base/'viewer'
    viewer.mkdir(exist_ok=True)
    for name,local in [('pdf.min.mjs','pdf.js'),('pdf.worker.min.mjs','worker.js')]:
        src=get(rec/name)
        require('export{' in src,'Unexpected PDF.js build')
        code=src.rsplit('export{',1)[0].replace('import.meta.url','document.baseURI')
        put(viewer/local,"// Modified for local use in George W. Bush Daily Diary. Classic script with module exports removed and local base URI.\n;(function(){'use strict';\n"+code+"\n})();\n")
    shutil.copyfile(rec/'pdfjs-license.txt',viewer/'pdfjs-license.txt')

def make_site(base):
    for name in ['app.js','style.css','mark.svg','hero.jpg','excerpts.js']:
        shutil.copyfile(rec/name,base/name)
    shutil.copytree(rec/'positions',base/'positions',dirs_exist_ok=True)
    page=get(rec/'index.html').replace('<html lang="en">','<html lang="en" data-closed>')
    page=page.replace('<head>',"""<head>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self' file: 'unsafe-inline'; script-src 'self' file:; img-src 'self' file: data: blob:; font-src data: blob:; frame-src 'self' file:; connect-src 'none'; base-uri 'none'; form-action 'none'">""")
    page=page.replace('<body>','<body><noscript><p class="wrap"><a href="BROWSE.html">Open the plain index. No JavaScript required.</a></p></noscript>')
    page=page.replace('<div id="list"></div>','<div id="list"><p><a href="BROWSE.html">Open the plain index</a></p></div>')
    page=re.sub('<a href="#download".*?</a>','<a class="btn" href="BROWSE.html"><span data-icon="book"></span>Plain index</a>',page)
    page=re.sub('<dialog id="downloadDialog".*?</dialog>','',page,flags=re.S)
    page=re.sub('<div class="links">.*?</div>', '<div class="links"><a href="BROWSE.html">Plain index</a><a href="CHECK.html">Check files</a><a href="START-HERE.txt">Offline help</a></div>',page,flags=re.S)
    require('href="http' not in page and 'src="http' not in page,'External link remains')
    put(base/'index.html',page)
def assemble(base):
    folders=json.loads(get(rec/'folders.json'))
    days=[json.loads(line) for line in get(rec/'days.jsonl').splitlines()]
    require(len(folders)==513 and len(days)==2923,'Unexpected coverage')
    for fr in folders:
        require(sha_file(base/'originals'/fr['file'])==fr['hash'],'Check original '+fr['file'])
    for i,r in enumerate(days):
        key=r['date']
        require(key==str(datetime.date(2001,1,20)+datetime.timedelta(days=i)),'Unexpected date')
        if r['kind']=='Gap':continue
        require(r['filename']=='pdf/'+key[:4]+'/Bush-'+key+'.pdf','Unexpected path')
        prefix='window.localPDFs["'+key+'"]="'
        packed=get(rec/'days'/(key+'.js'))
        require(packed.startswith(prefix) and packed.endswith('";'),'Invalid local PDF script')
        data=base64.b64decode(packed[len(prefix):-2],validate=True)
        require(sha(data)==r['sha'] and len(data)==r['size'],'PDF mismatch for '+key)
        target=base/r['filename']
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
    require(sum(bool(r['filename']) for r in days)==606,'Incorrect PDF count')
    put(base/'records.js','const folders='+js(folders)+', rows='+js(days)+';')
    csv_index(base,days,folders)
    make_plain(base,days,folders)
    make_site(base)
    viewer_files(base)
    for name in ['START-HERE.txt','CHATGPT-5.4.txt']:
        shutil.copyfile(rec/name,base/name)
    hashes={p.relative_to(base).as_posix():sha_file(p) for p in files(base) if p!=base/'CHECK.html'}
    put(base/'CHECK.html',get(rec/'check.template').replace('EXPECTED_HASHES',js(hashes)))
    hashes['CHECK.html']=sha_file(base/'CHECK.html')
    put(base/manifest,''.join(hashes[k]+'  '+k+'\n' for k in sorted(hashes)))
    verify(base)
def main():
    if sys.argv[1:]==['verify']:
        verify(root)
    elif sys.argv[1:]==['assemble'] and not (root/manifest).exists() and not (root/'pdf').exists() and not (root/'index.html').exists():
        assemble(root)
    elif len(sys.argv)==3 and sys.argv[1]=='rebuild':
        target=Path(sys.argv[2]).expanduser().resolve()
        require(not target.exists() and root not in target.parents,'Choose a new folder outside the current kit.')
        verify(root,True)
        target.mkdir(parents=True)
        for name in ['originals','recovery']:
            shutil.copytree(root/name,target/name,ignore=shutil.ignore_patterns('__pycache__','.DS_Store','Thumbs.db','desktop.ini'))
        assemble(target)
        require((target/manifest).read_bytes()==(root/manifest).read_bytes(),'Rebuilt manifest differs. Compare folders before using.')
        print('Original and restored manifests match. Open',target/'index.html')
    else:
        sys.exit('Usage: python reconstruct.py verify | rebuild NEW_DIRECTORY')
if __name__=='__main__':
    try: main()
    except Exception as exc: sys.exit('STOP. '+str(exc))
