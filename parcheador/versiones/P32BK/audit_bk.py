#!/usr/bin/env python3
"""Abbreviation inventory, with explicit decisions and physical constraints."""
from build_bk import *
def main(jp,bj,patch,report,dest):
 src=jp.read_bytes()
 def load(p):
  d=p.read_bytes();sp=[r for *_,s in windows(d) for r in s];f=get_iso_records(d,sp)
  def get(k):
   a,n,_=f[k];z,h=exact(d,sp,a,n);z=bytearray(z)
   for p,q,t in h:z[p-a:q-a]=src[t:t+q-p]
   return bytes(z)
  return get(EB),start_members(get(ST))
 eo,st=load(bj);en,_=load(patch);q=json.loads(report.read_text())
 def decode_mix(z):
  out='';i=0
  while i<len(z):
   c=z[i]
   if c==240 and i+1<len(z) and 64<=z[i+1]<64+len(EX):out+=EX[z[i+1]-64];i+=2
   elif c==129 and i+1<len(z):out+=z[i:i+2].decode('cp932','replace');i+=2
   else:out+=chr(c);i+=1
  return out
 pat=r'(?i)(?<![a-záéíóúñ])(?:dem|sup|s|g|dir|at|alfanum|armad|pur|purif|enem|máx|obj|m|osc|vel|elem|índ|div|def|res|o|téc|hab|exp|mov|rec|rep|recup|apt|eq|ef|prot|resist|ac|dañ|dist|n[úu]m|min|max|inv|sig|ant|pt|pts|niv|rev|pred|pers|car|inc|disp|pos|acc|esp|comb|des|pot|reg|crit|crít|tec|ins|ord|atr)\.(?!\.)'
 cand={}
 for m in re.finditer(rb'(?<![^\x00])(?:[ -~]|\xf0[\x40-\x51]|\x81[\x40-\xfc]){2,100}\x00',eo[766000:796000]):
  s=decode_mix(m[0][:-1])
  if re.search(pat,s):cand[m.start()+766000]=s
 for r in q['labels']:cand[r['source']]=r['old']
 expanded={r['source']:r for r in q['labels']};lines=[]
 for p,s in sorted(cand.items()):
  r=dict(resource='EBOOT.BIN',offset=p,original=s,proposal='',status='pendiente_geometria_contexto',pixels='',budget='',bytes_needed='',reason='Confirmar ancho real, consumidores y significado antes de ampliar.')
  if p in expanded:
   z=expanded[p];r.update(proposal=z['new'],status='ampliada',pixels=z['width']+1,budget=z['budget'],bytes_needed=z['bytes_needed'],reason='Puntero reubicado; avance real del motor más 1 px de margen.')
  elif p==789232:
   full='Puerta del Mundo Oscuro';px=measured(en,enc_es(full))+1;r.update(proposal=full,status='conservar_ancho',pixels=px,budget=75,bytes_needed=len(enc_es(full))+1,reason='La interfaz estrecha no admite la cadena completa.')
  elif p in (792392,792412):
   r.update(status='pendiente_formato_numerico',reason='Formato printf: medir número máximo y conservar conversiones.')
  elif p in (792949,792971,792994,793018):
   full=s.replace('Vel.','Velocidad',1);r.update(proposal=full,status='bloqueada_ubicacion',bytes_needed=len(enc_es(full))+1,reason='Cadenas contiguas; exige reubicar referencias sin pisar la siguiente.')
  elif p==793764:
   r.update(proposal='Prueba divina',status='bloqueada_clave',reason='Clave comparada por la lógica; sincronizar comparación y consumidores.')
  lines.append(r)
 for m in re.finditer(rb'(?:Alcance|Potencia) purif\. \+\d+',st['skill.dat']):
  s=dec_es(m[0]);full=s.replace('purif.','purificación');assert len(m[0])+1<=20 and len(enc_es(full))+1>20
  lines.append(dict(resource='skill.dat',offset=m.start(),original=s,proposal=full,status='bloqueada_20_bytes',pixels='',budget='',bytes_needed=len(enc_es(full))+1,reason='Campo nominal de 20 bytes, incluida terminación; no sobrescribir descripción.'))
 for m in re.finditer(rb'Facilita la subida de nivel de (?:DEF|RES)\.',st['kis.dat']):
  s=dec_es(m[0]);lines.append(dict(resource='kis.dat',offset=m.start(),original=s,proposal=s,status='conservar_codigo',pixels='',budget='',bytes_needed='',reason='DEF y RES son códigos de estadísticas; punto final de oración.'))
 with dest.open('w',encoding='utf-8',newline='') as h:
  w=csv.DictWriter(h,fieldnames=lines[0].keys());w.writeheader();w.writerows(lines)
 print(len(lines),dict(Counter(r['status'] for r in lines)))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
