"""Extract per-deck observations from ID.pdf / ID.pptx files. Never execute embedded content."""
import hashlib
import re
import statistics
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

PML = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
DRAW = '{http://schemas.openxmlformats.org/drawingml/2006/main}'


def pptx_pages(path):
    with zipfile.ZipFile(path) as archive:
        pres = ET.fromstring(archive.read("ppt/presentation.xml"))
        size = pres.find(PML + "sldSz")
        ratio = int(size.get("cx")) / int(size.get("cy"))
        rels = ET.fromstring(archive.read("ppt/_rels/presentation.xml.rels"))
        targets = {rel.get("Id"): rel.get("Target") for rel in rels}
        for slide in pres.find(PML + 'sldIdLst'):
            target = targets[slide.get(REL + 'id')]
            part = target[1:] if target.startswith("/") else "ppt/" + target
            page = ET.fromstring(archive.read(part))
            text = '\n'.join(''.join(n.text or '' for n in p.iter(DRAW+'t'))
                             for p in page.iter(DRAW + 'p'))
            pictures = len(list(page.iter(PML + 'pic')))
            tables = len(list(page.iter(DRAW + 'tbl')))
            charts = len(list(page.iter('{http://schemas.openxmlformats.org/drawingml/2006/chart}chart')))
            yield text, ratio, pictures, tables, charts


def pdf_pages(path):
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    with pymupdf.open(path) as doc:
        for page in doc:
            yield page.get_text(), page.rect.width / page.rect.height, len(page.get_image_info()), None, None


def measure(path):
    pages = list(pptx_pages(path) if path.suffix.lower() == '.pptx' else pdf_pages(path))
    if not pages:
        raise ValueError("No slides or pages found")
    texts = [p[0] for p in pages]
    all_text = '\n'.join(texts)
    tokens = re.findall(r'[一-鿿]|[a-zA-Z]+', all_text)
    han = len(re.findall(r'[一-鿿]', all_text))
    backup = [i for i, txt in enumerate(texts,1) if i > len(pages) / 2 and
              re.search(r'(?im)^\s*(?:back[ -]?up(?: slides?)?|appendix|附录|备用页?|备份(?:页|材料)?|补充材料)\s*[:：\d.]*\s*$', txt)]
    return dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), pages=len(pages),
                aspect=round(statistics.median(p[1] for p in pages),3),
                landscape=round(sum(p[1]>=1.2 for p in pages)/len(pages),3),
                han_share=round(han/max(1,len(tokens)),3), tokens=len(tokens),
                multi_picture=sum(p[2]>=2 for p in pages),
                tables=sum(p[3] for p in pages) if path.suffix.lower()=='.pptx' else '',
                charts=sum(p[4] for p in pages) if path.suffix.lower()=='.pptx' else '',
                backup_marker=backup[0] if backup else ''), texts


if __name__ == '__main__':
    import sys
    import json
    for name in sys.argv[1:]:
        print(json.dumps(measure(Path(name))[0], ensure_ascii=False))

