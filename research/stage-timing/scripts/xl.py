import zipfile, re, sys, xml.etree.ElementTree as ET
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
def col(ref):
    s=re.match(r'[A-Z]+',ref).group(); n=0
    for c in s: n=n*26+ord(c)-64
    return n-1
def sheets(path):
    z=zipfile.ZipFile(path)
    ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',NS):
            ss.append(''.join(t.text or '' for t in si.iter('{%s}t'%NS['m'])))
    wb=ET.fromstring(z.read('xl/workbook.xml'))
    rels={r.get('Id'):r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
    out=[]
    for s in wb.find('m:sheets',NS):
        rid=s.get('{%s}id'%NS['r']); t=rels[rid]
        t=t.lstrip('/'); t=t if t.startswith('xl/') else 'xl/'+t
        out.append((s.get('name'),t))
    return z,ss,out
def rows(z,ss,target):
    for ev,el in ET.iterparse(z.open(target)):
        if el.tag.endswith('}row'):
            r=[]
            for c in el.findall('m:c',NS):
                i=col(c.get('r'))
                while len(r)<=i: r.append(None)
                t=c.get('t'); v=c.find('m:v',NS)
                if t=='inlineStr': val=''.join(x.text or '' for x in c.iter('{%s}t'%NS['m']))
                elif v is None: val=None
                elif t=='s': val=ss[int(v.text)]
                elif t in('str','e','b'): val=v.text
                else:
                    try: val=float(v.text)
                    except: val=v.text
                r[i]=val
            yield r
            el.clear()
if __name__=='__main__':
    z,ss,sh=sheets(sys.argv[1])
    for name,t in sh:
        n=0;hdr=None;samp=[]
        for r in rows(z,ss,t):
            n+=1
            if n<=4: samp.append(r)
        print('=== SHEET',name,'rows(incl header)',n)
        for r in samp: print('  ',[ (str(x)[:30] if x is not None else None) for x in r][:60])
