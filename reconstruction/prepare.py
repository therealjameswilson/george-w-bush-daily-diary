"""Run from a checkout with the original folder PDFs and a fresh destination.
python3 reconstruction/prepare.py ORIGINALS NEW_DIRECTORY
"""
from pathlib import Path
import base64,json,sys,shutil,subprocess,hashlib
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
here=Path(__file__).resolve().parent
web=here.parent
source=Path(sys.argv[1]).resolve()
kit=Path(sys.argv[2]).resolve()
kit.mkdir()
rec=kit/'recovery'
(rec/'days').mkdir(parents=True)
(kit/'originals').mkdir()
def compact(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False)
def write(path,text):path.write_bytes(text.encode('utf8'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
s=(web/'records.js').read_text(encoding='utf8')
folders,days=map(json.loads,s[len('const folders='):-1].split(', rows='))
ocr=json.loads((web/'excerpts.js').read_text(encoding='utf8').split('=',1)[1][:-1])
assert len(days)==len(ocr)==2923
write(rec/'folders.json',compact(folders)+'\n')
write(rec/'days.jsonl',''.join(compact(d)+'\n' for d in days))
write(rec/'search.txt',''.join(d['date']+'\t'+' '.join(t.split())+'\n' for d,t in zip(days,ocr)))
for fr in folders:
    p=source/fr['file']
    assert digest(p)==fr['hash'],p
    shutil.copyfile(p,kit/'originals'/fr['file'])
for d in days:
    if d['filename']:
        key=d['date']
        p=web/d['filename']
        assert digest(p)==d['sha'],p
        write(rec/'days'/(key+'.js'),'window.localPDFs["'+key+'"]="'+base64.b64encode(p.read_bytes()).decode('ascii')+'";')
for name in ['index.html','app.js','style.css','hero.jpg','mark.svg','pdf.min.mjs','pdf.worker.min.mjs','pdfjs-license.txt','excerpts.js']:
    shutil.copyfile(web/name,rec/name)
shutil.copytree(web/'positions',rec/'positions')
for name in ['START-HERE.txt','FORMAT.txt','CHATGPT-5.4.txt','check.template','reconstruct.py']:
    shutil.copyfile(here/name,rec/name)
subprocess.run([sys.executable,'-I','-S',str(rec/'reconstruct.py'),'assemble'],check=True)
assert (kit/'records.js').read_bytes()==(web/'records.js').read_bytes()
assert (kit/'provenance.csv').read_bytes()==(web/'provenance.csv').read_bytes()
for small in [False,True]:
    archive=kit.parent/('George-W-Bush-Daily-Diary.zip' if small else kit.name+'.zip')
    with ZipFile(archive,'x',ZIP_DEFLATED,compresslevel=2) as z:
        for p in sorted(kit.rglob('*')):
            if not p.is_file() or p.name=='.DS_Store':continue
            name=p.relative_to(kit).as_posix()
            if small:
                if name.startswith(('originals/','recovery/')) and not name.startswith('recovery/days/'):continue
                if name in ['CHECK.html','CHATGPT-5.4.txt','BROWSE.html','SHA256SUMS.txt','START-HERE.txt']:continue
                if name=='index.html':p=web/name
            z.write(p,name,compress_type=ZIP_STORED if p.suffix in ['.pdf','.jpg'] else ZIP_DEFLATED)
        if small:
            for name in ['README.txt','pdf.min.mjs','pdf.worker.min.mjs','pdfjs-license.txt']:
                z.write(web/name,name)
    with archive.open('rb') as f:
        h=hashlib.sha256()
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    write(Path(str(archive)+'.sha256'),h.hexdigest()+'  '+archive.name+'\n')
    print(archive.name,archive.stat().st_size,h.hexdigest(),flush=True)
