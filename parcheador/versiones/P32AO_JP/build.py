#!/usr/bin/env python3
"""P32AO: guarded localization of duplicate fixed fields and executable labels.
Reuses the locally supplied P32AN candidate and its established Spanish fields.
No full game or assets distributed; runtime validation remains required.
"""
import sys, json, hashlib, struct, shutil, subprocess, gzip, bisect, collections, re, argparse
from pathlib import Path
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AN_SELECTOR'))
import selector as selector
b=selector.b;d=selector.d
prior=b.load(V/'P32AL_PILOTO/qa_regresion/audit_readonly.py')
PIN='3ab59331346c2a479ba4f2ab32aec550119a5f26e983bdf48c28a7a178162b12'
CUSTOM={v:k for k,v in b.font.CODES.items()}
MAP={0:'Ciudad de Pot-au-Feu',3:'Fortaleza Montblanc',4:'Monte Tarta',5:'Casa del número 4',6:'Bosque Meunière',7:'Valle Eringa',8:'Gran Champiñón',9:'Castillo Cresson',10:'Selva',13:'Ciudad de Utsusemi',14:'Colina Choux Fleurs',16:'Caída del Escargot',17:'Biblioteca real',18:'Casa de Angélica',19:'Cueva de los Retos',20:'Cima del Halo Angelical',22:'Castillo de Baal',23:'Nuevo castillo de Baal',24:'Verdadero castillo de Baal',25:'Aldea Croqueta',26:'Cueva de Vinagreta',28:'Gran foco de oscuridad',29:'Afueras de Montblanc',30:'Isla secreta',31:'Prueba 3',32:'Prueba 2',33:'Prueba 1'}
# Title catalogue: preserve existing English track titles; contextual Spanish
# labels for the remaining ones, pending editorial/music-player verification.
MUSIC=['Leyenda de la Santa de la Luz','Folly Bells (inédita)','Prólogo','Mientras brilla','El alma al desnudo','Grand Paprika','Happy-go-lucky','Magical Holic','Endless Journey','Panic Panic','First Trip','Tierra de Rosenqueen','Valle Eringa','Saint of Legend','¿Es amor? ¡Es broma!','Heroes','Félicitation (inédita)','Solitaire','Crazy Pianist','Fears for Tears','Marcha de los mártires','Creamy Dreamer','Great Wilder','Old Sweet Melody','Fatima','Miracle Attack','God Bless Prier!','Sentimientos desbordantes','Los milagros ocurren','Prólogo (Prier, Señora Demonio)','Black Mass','Leyenda de la Santa Oscura']
# Reversible abbreviations only in legacy short fields. Extended Spanish
# name/description is preserved intact, including markers and gameplay facts.
SHORT={
'com.dat':{(58,0):'Robot transformable',(62,0):'Patada en el trasero',(68,0):'Patada a la ingle'},
'skill.dat':{(31,8):'Guardia triple',(40,8):'Respirar hondo',(41,8):'Cura milagrosa',(47,8):'Bendición divina'},
'magic.dat':{
**{(i,10):'Atributo '+c+' +' for i,c in enumerate(['rojo','verde','amarillo','azul','morado','agua','blanco'],8)},
(67,10):'Cañón magnético',(68,10):'Cañón magnético',(100,10):'Puñetazo de 50 años',(101,10):'Patada de 50 años',(111,10):'¡Al ataque, hadas!',(112,10):'Salva mejorada',(120,10):'¡Así vive, miau!',(227,10):'¡Cambio de bastón!',(290,10):'¡Monstruo Flonne!',
**{(i,33):t for i,t in {
21:'Destroza al rival con una potente patada voladora.',
22:'Dos patadas que hacen temblar la tierra.',
23:'Un golpe que haría arrepentirse hasta al demonio.',
24:'Gira el bastón sagrado y golpea al rival.',
25:'Golpe de bastón sagrado a máxima potencia.',
26:'Invoca la cría del guardián y ataca en el área.',
30:'Puños y patadas que aniquilan al señor demonio.',
33:'Milagro sanador de la Orden de la Doncella.',
34:'Milagro sanador superior de la Orden.',
35:'Milagro sanador supremo de la Orden.',
38:'La marcha de setas causa gran daño al rival.',
45:'Milagro sanador de la Orden de la Doncella.',
46:'Milagro sanador superior de la Orden.',
47:'Milagro sanador supremo de la Orden.',
48:'Hace que el rival se arrepienta a bofetadas.',
49:'Golpe vital: si acierta, causa gran daño.',
50:'Golpe del libro sagrado: reduce atributos.',
51:'Fuego divino. Milagro básico de Alouette.',
52:'Rayo divino. Milagro intermedio de Alouette.',
54:'Luz de las diosas. Milagro final de Alouette.',
60:'Dos pistolas disparan balas de fuego y hielo.',
61:'Ametralladora: ráfaga de balas de fuego.',
62:'Arma final que destruye hasta al dios demonio.',
63:'Arma que aniquila demonios de rango señor.',
69:'Espada real cuyo poder aniquila monstruos.',
70:'Espada real con el poder del relámpago.',
71:'Espada real capaz de abatir hasta un dragón.',
76:'Espada real capaz de abatir al señor demonio.',
79:'Barre al enemigo con una espada de aura.',
80:'Atraviesa al rival con una espada de aura.',
81:'Aniquila a todos en el área con espada de aura.',
86:'Atrapa al objetivo con una espada de aura.',
89:'Espada de rayos que somete demonios.',
90:'Despedaza a quienes estén en el área.',
91:'Técnica atribuida al rey de cierto reino.',
92:'Combate el veneno con técnicas demoníacas.',
93:'Lanza la ardiente energía de la espada.',
94:'Entrega HP y SP a la espada para aniquilar.',
97:'Parte al rival y a la luna en dos.',
99:'Puño divino que abate al dios demonio de un golpe.',
100:'Estocada definitiva con el peso de 50 años.',
101:'Patada definitiva con el peso de 50 años.',
102:'Puño sagrado hallado tras años de disciplina.',
104:'Puño de maestro que no admite errores.',
110:'Llama a aliados para lanzar una salva de flechas.',
112:'Salva de flechas potentes con ayuda de aliados.',
114:'Golpea la cabeza con enormes garras, miau.',
115:'Perfora puntos vitales con garras, miau.',
116:'Cuando arde su espíritu, sus manos llamean, miau.',
117:'Al enfurecerse, sus manos invocan meteoros, miau.',
118:'Al rugir, sus manos se llenan de rayos, miau.',
119:'Al gritar, sus manos se cubren de púas, miau.',
125:'Se divide y ataca con la banda Mini Chocolat.',
129:'Calcina a quienes estén en el área.',
130:'Muerte aleatoria de quienes estén en el área.',
131:'Altera el estado de quienes estén en el área.',
134:'Líquido tóxico: daña y envenena al rival.',
136:'Corta con fuerza a quienes estén en el área.',
140:'Duerme a los del área con un polvo extraño.',
141:'Corrompe al rival con movimientos extraños.',
142:'Invoca incontables setas para atacar el área.',
143:'Invoca al espíritu de las setas: ataque de área.',
145:'Genera Kinoko Jiru y se recupera por completo.',
147:'Llamas intensas dañan a quienes estén en el área.',
149:'Consume todos los SP: gran daño en el área.',
150:'Daña al rival con electricidad estática.',
151:'Danza seductora: convierte al rival en Keukegen.',
153:'Invoca al dios del cabello: ataque de área.',
157:'Golpe con todo su peso y fuerza.',
159:'Paraliza mediante hipnosis a los del área.',
160:'Láser de calabaza: ataque de área.',
162:'Consume todos los SP: gran daño en el área.',
165:'Chorro de agua que cura a los del área.',
168:'Duerme a los del área con un hermoso canto.',
169:'Dispara a puntos vitales de los del área.',
173:'Polvo extraño que sella la magia en el área.',
177:'Aliento de seta: envenena y daña en el área.',
178:'Genera Kinoko Jiru y se recupera por completo.',
179:'Invoca al espíritu de las setas: ataque de área.',
180:'Su ternura corrompe a quienes estén en el área.',
181:'Invoca aliados del bosque para atacar el área.',
192:'Ataque elegante como una reverencia.',
193:'Inmoviliza a los del área el siguiente turno.',
194:'Embiste al enemigo con su espléndido cuerpo.',
195:'Ataca a los del área con energía espiritual.',
196:'Ataca a los del área con energía espiritual.',
199:'Ráfaga de puños que daña a los del área.',
207:'Altera el estado de quienes estén en el área.',
225:'Los demonios del señor demonio arrasan todo.',
226:'El poder del señor demonio aniquila toda vida.',
279:'Variante del Tajo Cruzado del Gran Señor Demonio.',
280:'Laharl lanza energía de rango señor demonio.',
281:'Espada suprema capaz de cortar el espacio.',
290:'Monstruo espacial: ¡la mayor crisis del siglo!',
298:'Destroza al rival con una potente patada voladora.',
299:'Dos patadas que hacen temblar la tierra.',
302:'Golpe de bastón sagrado a máxima potencia.',
303:'Invoca la cría del guardián y ataca en el área.',
308:'Destroza al rival con una potente patada voladora.',
309:'Dos patadas que hacen temblar la tierra.',
311:'Gira el bastón sagrado y golpea al rival.',
312:'Golpe de bastón sagrado a máxima potencia.',
313:'Invoca la cría del guardián y ataca en el área.',
}.items()}
}}
for i in range(54,62):SHORT['skill.dat'][i,8]='Alcance purif. +'+str(i-53)
for i in range(62,72):SHORT['skill.dat'][i,8]='Potencia purif. +'+str(i-61)
def decode(raw):return prior.decode_units(raw,CUSTOM,True)[0]
def enc(txt):
    # Keep unsupported accents in official name via CP932 where possible,
    # otherwise use the equivalent unaccented character (è only).
    return b.ascii_private(txt.replace('è','e').replace('ï','i'))
def patch_field(field,val,where):
    old=field.split(b'\0')[0]
    b.require(prior.JAPANESE.search(decode(old)),f'not Japanese {where}')
    b.require(not any(field[len(old):]),f'non-padding {where}')
    b.require(len(val)<len(field) and b'\0' not in val and not prior.JAPANESE.search(decode(val)),f'overflow or Japanese {where}: {len(val)}/{len(field)}')
    return val.ljust(len(field),b'\0')
def patch_elf(elf):
    out=bytearray(elf);changes=[]
    for i,label in MAP.items():
        a=764558+i*40;field=elf[a:a+30];out[a:a+30]=patch_field(field,enc(label),('map',i));changes.append((a,30,'map'))
    for i,label in enumerate(MUSIC):
        a=709808+i*64;field=elf[a:a+64];old=field.split(b'\0')[0];val=enc(label)
        b.require(old and not any(field[len(old):]) and len(val)<64,'music slot')
        out[a:a+64]=val.ljust(64,b'\0');changes.append((a,64,'music'))
    # Fixed name-editor headings, NOT the selectable kana/kanji alphabet.
    for i in range(54):
        a=780732+53*i;field=elf[a:a+53];old=field.split(b'\0')[0]
        txt=old.decode('cp932')
        if i==0:label='Katakana'
        elif i==1:label='Alfanum.'
        elif i==2:label='Kanji'
        elif i==3:label='Hiragana'
        else:
            b.require(txt.startswith('漢字') and len(txt)==3,'kanji page heading')
            kana='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわ'
            roman='a i u e o ka ki ku ke ko sa shi su se so ta chi tsu te to na ni nu ne no ha hi fu he ho ma mi mu me mo ya yu yo ra ri ru re ro wa'.split()
            label='Kanji '+roman[kana.index(txt[-1])]
        out[a:a+53]=patch_field(field,enc(label),('name heading',i));changes.append((a,53,'name heading'))
    for a,label in ((784280,'(Jefe)'),(784296,'Efecto atributo')):
        field=elf[a:a+15];b.require(elf[a+15]==255,'field delimiter')
        if len(enc(label))>=15:label='Efecto elem.'
        out[a:a+15]=patch_field(field,enc(label),('status',a));changes.append((a,15,'status'))
    # Native save-error table: original pointers verified, same allocated size,
    # preserve the special Memory Stick glyph as encoded in the source.
    save=[
       (858164,'No hay Memory Stick⑪.'),(858212,'Para guardar los datos del juego,'),(858252,'hacen falta 480 KB libres.'),(858292,'¿Iniciar el juego sin guardar?'),
       (858324,'No hay espacio en Memory Stick⑪.'),(858372,'¿Borrar datos innecesarios?'),(858404,'Sin espacio en Memory Stick⑪,'),(858452,'¿Iniciar el juego?'),
       (858488,'¿Cancelar el guardado?'),(858520,'Sin espacio en Memory Stick⑪.'),(858568,'¿Volver al juego?'),(858604,'Cargando datos para guardar.'),
       (858644,'Espera un momento.'),(858672,'Preparando el borrado.'),(858700,'¿Guardar los datos?'),(858724,'Puedes importar datos.'),
       (858752,'Fin del guardado.'),(858776,'¿Confirmas?'),(858796,'Reiniciar modo Etna'),(858820,'Reiniciar historia'),
       (858840,'¿Cancelar carga de la partida?'),(858884,'Inserta Memory Stick⑪.'),(858928,'(Si no guardas,'),(858952,'Comprobando Memory Stick⑪.'),(858992,'no podrás importar datos en la historia).'),(859044,'no podrás importar datos en el modo Etna).')]
    for i,(a,label) in enumerate(save):
        z=save[i+1][0] if i+1<len(save) else 859104
        field=elf[a:z];old=field.split(b'\0')[0]
        b.require(struct.pack('<I',selector.BASE+a) in elf[762000:762400],'save pointer not present')
        parts=label.split('⑪');val='⑪'.encode('cp932').join(enc(x) for x in parts)
        b.require(old.count('⑪'.encode('cp932'))==val.count('⑪'.encode('cp932')),'special glyph regression')
        out[a:z]=patch_field(field,val,('save',a));changes.append((a,z-a,'save'))
    return bytes(out),changes
# Prefix, stride, source field bounds, existing extended Spanish field bounds.
TABLES={'com.dat':(8,256,[(0,23,92,128),(23,80,128,248)]),
'magic.dat':(16,256,[(10,33,212,248),(33,90,108,212)]),
'skill.dat':(16,128,[(8,29,86,128)]),'mapinfo.dat':(16,128,[(4,88,88,128)])}
def tables(start):
    edits={};journal=[]
    for name,(head,stride,fields) in TABLES.items():
        raw=start[name];out=bytearray(raw)
        for i in range((len(raw)-head)//stride):
            base=head+i*stride
            for a,z,c,e in fields:
                field=raw[base+a:base+z];old=field.split(b'\0')[0]
                if not prior.JAPANESE.search(decode(old)):continue
                other=raw[base+c:base+e].split(b'\0')[0]
                b.require(other and not prior.JAPANESE.search(decode(other)),f'extended translation unavailable {name} {i} {a}')
                key=(i,a);custom=SHORT.get(name,{}).get(key)
                if custom is None:
                    val=other
                else:
                    # Preserve original category/symbol marker on magic descriptions.
                    prefix=old[:2]+b' ' if name=='magic.dat' and a==33 and old.startswith(b'\x87') else b''
                    val=prefix+enc(custom)
                out[base+a:base+z]=patch_field(field,val,(name,i,a))
                journal.append(dict(resource=name,index=i,offset=base+a,capacity=z-a-1,old_bytes=len(old),new_bytes=len(val),adapted=custom is not None,extended_unchanged=True))
        edits[name]=bytes(out)
    return edits,journal
def pack_start(iso,mods,packer,scratch):
    packed=b.font.member(iso,'PSP_GAME/USRDIR/START_JP.LZS')
    dec=b.font.decompress(packed);data=bytearray(dec)
    n=struct.unpack_from('<I',dec)[0];at=16+32*n;prev=0;found=set()
    for i in range(n):
        end,name=struct.unpack_from('<I28s',dec,16+32*i);name=name.split(b'\0')[0].decode()
        if name in mods:
            b.require(end-prev==len(mods[name]),'member size')
            data[at+prev:at+end]=mods[name];found.add(name)
        prev=end
    b.require(found==set(mods),'missing members')
    (scratch/'start.raw').write_bytes(data)
    subprocess.run([str(packer.resolve()),str(scratch/'start.raw'),str(scratch/'start.lzs'),packed[:4].rstrip(b'\0').decode(),str(packed[12])],check=True)
    res=(scratch/'start.lzs').read_bytes();b.require(b.font.decompress(res)==bytes(data),'LZS roundtrip')
    return res
def build(base,out,packer,scratch,report):
    b.require(b.file_sha(base)==PIN,'P32AN input mismatch')
    elf=b.font.member(base,'PSP_GAME/SYSDIR/EBOOT.BIN');newe,labels=patch_elf(elf)
    st=b.font.extract(base);mods,journal=tables(st)
    for n,raw in mods.items():print(n,'edited',sum(x['resource']==n for x in journal))
    packed=pack_start(base,mods,packer,scratch)
    iso=b.members_iso(base);sizes={};shutil.copyfile(base,out)
    # Last Japanese 0x32 script anchor: exact, fixed-length brand label.
    pack=b.font.member(base,'PSP_GAME/USRDIR/SCRIPTPACK.DAT');newpack=bytearray(pack)
    count=struct.unpack_from('<I',pack,12)[0];found=False
    for i in range(count):
        name,off,size,_=struct.unpack_from('<32sIII',pack,16+44*i)
        if name.split(b'\0')[0]!=b'script12.dat':continue
        a=off+35597;old='日本一ソフトウェア'.encode('cp932');val=b'Nippon Ichi Softw.'
        b.require(len(old)==len(val)==18 and pack[a-3:a]==b'\0\x32\x13' and pack[a:a+18]==old and pack[a+18]==0,'script company label')
        newpack[a:a+18]=val;found=True
    b.require(found,'script12 not found')
    members={'PSP_GAME/SYSDIR/EBOOT.BIN':newe,'PSP_GAME/USRDIR/START_JP.LZS':packed,'PSP_GAME/USRDIR/SCRIPTPACK.DAT':bytes(newpack)}
    with out.open('r+b') as f:
        for n,data in members.items():
            at,size,record=iso[n];alloc=((size+2047)//2048)*2048
            if len(data)>alloc:
                b.require(n.endswith('/START_JP.LZS') and at+alloc==base.stat().st_size and all(x[0]<=at for x in iso.values()),'only final extent may grow')
                new_end=at+((len(data)+2047)//2048)*2048
                f.seek(16*2048);pvd=f.read(2048);f.seek(17*2048);terminator=f.read(7)
                b.require(pvd[:7]==b'\x01CD001\x01' and terminator==b'\xffCD001\x01' and struct.unpack_from('<I',pvd,80)[0]==base.stat().st_size//2048 and struct.unpack_from('>I',pvd,84)[0]==base.stat().st_size//2048,'volume descriptor')
                f.truncate(new_end);sectors=new_end//2048
                f.seek(16*2048+80);f.write(struct.pack('<I',sectors)+struct.pack('>I',sectors))
            f.seek(at);f.write(data)
            if len(data)<size:f.write(b'\0'*(size-len(data)))
            if len(data)!=size:f.seek(record+10);f.write(struct.pack('<I',len(data))+struct.pack('>I',len(data)))
            sizes[n]=[size,len(data)]
    after=b.font.extract(out)
    b.require(set(after)==set(st) and all(after[k]==mods.get(k,v) for k,v in st.items()),'START members regression')
    b.require(b.font.member(out,'PSP_GAME/SYSDIR/EBOOT.BIN')==newe,'EBOOT reread')
    now=b.members_iso(out);b.require(set(iso)==set(now),'ISO file list')
    for n in iso:
        b.require(iso[n][0]==now[n][0] and iso[n][2]==now[n][2],'extent movement')
        if n not in members:b.require(b.font.member(base,n)==b.font.member(out,n),'untouched member '+n)
    remaining={}
    for n,(head,stride,fields) in TABLES.items():
        raw=after[n]
        remaining[n]=sum(bool(prior.JAPANESE.search(decode(raw[head+i*stride+a:head+i*stride+z].split(b'\0')[0]))) for i in range((len(raw)-head)//stride) for a,z,_,_ in fields)
    b.require(not any(remaining.values()),'Japanese still in targeted fields')
    q=dict(version='P32AO experimental',base_sha256=PIN,target_sha256=b.file_sha(out),map_labels=len(MAP),music_labels=len(MUSIC),other_eboot_labels=dict(collections.Counter(x[2] for x in labels if x[2] not in ('music','map'))),fixed_fields=dict(collections.Counter(x['resource'] for x in journal)),adapted_short_fields=sum(x['adapted'] for x in journal),remaining_targeted_fields=remaining,script_label=1,members=sizes,iso_growth_bytes=out.stat().st_size-base.stat().st_size,unchanged_START_members=len(st)-len(mods),unchanged_ISO_members=len(iso)-len(members),edits=journal,labels=labels,runtime_verified=False,release_allowed=False)
    report.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in q.items() if k not in ('edits','labels')})
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('base','out','packer','scratch','report'):p.add_argument(n,type=Path)
    a=p.parse_args();build(a.base,a.out,a.packer,a.scratch,a.report)
