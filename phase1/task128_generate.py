from pathlib import Path
import zipfile

def generate(d,mark):
 d=Path(d)
 (d/'optional.rtf').write_text(r'{\rtf1\ansi '+mark+'}')
 for ext,typ in [('odt','text'),('ods','spreadsheet'),('odp','presentation')]:
  with zipfile.ZipFile(d/('optional.'+ext),'w') as z:
   z.writestr('mimetype','application/vnd.oasis.opendocument.'+typ)
   z.writestr('content.xml','<?xml version="1.0"?><office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0"><office:body><office:'+typ+'>'+({'text':'<text:p>'+mark+'</text:p>','spreadsheet':'<table:table table:name="Sheet1"><table:table-row><table:table-cell office:value-type="string"><text:p>'+mark+'</text:p></table:table-cell></table:table-row></table:table>','presentation':'<draw:page draw:name="Page1"><draw:frame><draw:text-box><text:p>'+mark+'</text:p></draw:text-box></draw:frame></draw:page>'}[typ])+'</office:'+typ+'></office:body></office:document-content>')
 with zipfile.ZipFile(d/'optional.epub','w') as z:
  z.writestr('mimetype','application/epub+zip')
  z.writestr('META-INF/container.xml','<?xml version="1.0"?><container xmlns="urn:oasis:names:tc:opendocument:xmlns:container" version="1.0"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
  z.writestr('OEBPS/content.opf','<?xml version="1.0"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="id">128</dc:identifier><dc:title>Test</dc:title><dc:language>en</dc:language></metadata><manifest><item id="c" href="chapter.xhtml" media-type="application/xhtml+xml"/></manifest><spine><itemref idref="c"/></spine></package>')
  z.writestr('OEBPS/chapter.xhtml','<html xmlns="http://www.w3.org/1999/xhtml"><head><title>Test</title></head><body><p>'+mark+'</p></body></html>')
 with zipfile.ZipFile(d/'optional.pptx','w') as z:
  z.writestr('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/xml"/><Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/><Override PartName="/ppt/slides/slide1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/></Types>')
  z.writestr('ppt/presentation.xml','<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst></p:presentation>')
  z.writestr('ppt/_rels/presentation.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide1.xml"/></Relationships>')
  z.writestr('ppt/slides/slide1.xml','<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><p:cSld><p:spTree><p:sp><p:txBody><a:p><a:r><a:t>'+mark+'</a:t></a:r></a:p></p:txBody></p:sp></p:spTree></p:cSld></p:sld>')
 # Valid one-page PDF with a text layer and computed cross-reference offsets.
 stream=('BT /F1 18 Tf 72 720 Td ('+mark+') Tj ET').encode()
 objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',b'<< /Length '+str(len(stream)).encode()+b' >>\nstream\n'+stream+b'\nendstream']
 data=b'%PDF-1.4\n'; offsets=[]
 for n,obj in enumerate(objects,1):
  offsets.append(len(data));data+=str(n).encode()+b' 0 obj\n'+obj+b'\nendobj\n'
 xref=len(data);data+=b'xref\n0 6\n0000000000 65535 f \n'+b''.join(f'{o:010d} 00000 n \n'.encode() for o in offsets)+b'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n'+str(xref).encode()+b'\n%%EOF\n'
 (d/'optional.pdf').write_bytes(data)


def variants(d):
 # OOXML variants with their respective main-part content types; macros are optional.
 configs={
  'docm':('doc.docx','word/document.xml','application/vnd.ms-word.document.macroEnabled.main+xml'),
  'pptm':('optional.pptx','ppt/presentation.xml','application/vnd.ms-powerpoint.presentation.macroEnabled.main+xml'),
  'ppsx':('optional.pptx','ppt/presentation.xml','application/vnd.openxmlformats-officedocument.presentationml.slideshow.main+xml'),
  'ppsm':('optional.pptx','ppt/presentation.xml','application/vnd.ms-powerpoint.slideshow.macroEnabled.main+xml'),
  'xlsm':('sheet.xlsx','xl/workbook.xml','application/vnd.ms-excel.sheet.macroEnabled.main+xml'),
 }
 import xml.etree.ElementTree as ET
 ns='http://schemas.openxmlformats.org/package/2006/content-types'
 for ext,(source,part,ctype) in configs.items():
  with zipfile.ZipFile(d/source) as z: files={n:z.read(n) for n in z.namelist()}
  types=ET.fromstring(files.get('[Content_Types].xml',f'<Types xmlns="{ns}"><Default Extension="xml" ContentType="application/xml"/></Types>'.encode()))
  for node in list(types):
   if node.attrib.get('PartName')=='/'+part: types.remove(node)
  ET.SubElement(types,'{'+ns+'}Override',PartName='/'+part,ContentType=ctype)
  if ext=='xlsm':
   ET.SubElement(types,'{'+ns+'}Override',PartName='/xl/worksheets/sheet1.xml',ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml')
   rel=ET.fromstring(files['xl/_rels/workbook.xml.rels'])
   for node in rel: node.set('Type','http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet')
   files['xl/_rels/workbook.xml.rels']=ET.tostring(rel,encoding='utf-8',xml_declaration=True)
  files['[Content_Types].xml']=ET.tostring(types,encoding='utf-8',xml_declaration=True)
  files['_rels/.rels']=('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="'+part+'"/></Relationships>').encode()
  with zipfile.ZipFile(d/('optional.'+ext),'w',zipfile.ZIP_DEFLATED) as z:
   for n,data in files.items(): z.writestr(n,data)
