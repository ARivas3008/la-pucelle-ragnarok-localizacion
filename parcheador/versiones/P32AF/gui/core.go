package main
import (
 "bytes"
 "compress/gzip"
 "crypto/sha256"
 "embed"
 "encoding/binary"
 "encoding/hex"
 "encoding/json"
 "fmt"
 "io"
 "os"
 "path/filepath"
)
//go:embed manifest.json payload/*.gz
var assets embed.FS
const version = "P32AF"
const pbpHash = "25f4966d083bd683cc92f845863ff5f77a1c744349709579db82b2f73dc2a9e1"
type Entry struct {
 Key string `json:"key"`
 SourceSize int64 `json:"source_size"`
 TargetSize int64 `json:"target_size"`
 PatchSize int64 `json:"patch_size"`
 SourceSHA string `json:"source_sha256"`
 TargetSHA string `json:"target_sha256"`
 PatchSHA string `json:"patch_sha256"`
}
type Manifest struct {
 Version string `json:"version"`
 Format string `json:"format"`
 Entries []Entry `json:"entries"`
}
func hashBytes(b []byte) string { v:=sha256.Sum256(b);return hex.EncodeToString(v[:]) }
func checkFile(path string,size int64,want string) error {
 f,err:=os.Open(path);if err!=nil{return err};defer f.Close()
 st,err:=f.Stat();if err!=nil{return err};if !st.Mode().IsRegular() || (size>=0 && st.Size()!=size){return fmt.Errorf("tamaño o tipo incorrecto: %s",path)}
 h:=sha256.New();if _,err=io.Copy(h,f);err!=nil{return err}
 if hex.EncodeToString(h.Sum(nil))!=want{return fmt.Errorf("SHA-256 incorrecto: %s",path)};return nil
}
func name(k string) string {
 if k=="ISO"{return "La Pucelle Ragnarok - ES.iso"}
 return "DL_JP_0"+k[3:]+".EDAT"
}
func source(e Entry,iso,dlc string) string {if e.Key=="ISO"{return iso};return filepath.Join(dlc,name(e.Key))}
func readU64(r io.Reader)(int64,error){
 var n uint64
 if err:=binary.Read(r,binary.LittleEndian,&n);err!=nil{return 0,err}
 if n>uint64(1<<63-1){return 0,fmt.Errorf("entero fuera de rango")}
 return int64(n),nil
}
func replay(e Entry, src,dst string, blob []byte) error {
 if int64(len(blob))!=e.PatchSize || hashBytes(blob)!=e.PatchSHA{return fmt.Errorf("delta integrado dañado: %s",e.Key)}
 if err:=checkFile(src,e.SourceSize,e.SourceSHA);err!=nil{return err}
 f,err:=os.Open(src);if err!=nil{return err};defer f.Close()
 z,err:=gzip.NewReader(bytes.NewReader(blob));if err!=nil{return err};defer z.Close()
 head:=make([]byte,8);if _,err=io.ReadFull(z,head);err!=nil{return err}
 if string(head)!="LPCOPY03"{return fmt.Errorf("cabecera delta incorrecta")}
 out,err:=os.OpenFile(dst,os.O_CREATE|os.O_EXCL|os.O_RDWR,0600);if err!=nil{return err}
 defer out.Close()
 var pos int64
 buf:=make([]byte,1024*1024)
 for {
  op:=make([]byte,1);if _,err=io.ReadFull(z,op);err!=nil{return err}
  if op[0]==0{
   if pos!=e.TargetSize{return fmt.Errorf("longitud final incorrecta")}
   if n,tailErr:=z.Read(op);n!=0||tailErr!=io.EOF{return fmt.Errorf("cola o CRC inválido")};break
  }
  var r io.Reader;var n int64
  switch op[0]{
  case 1,3:
   off,x:=readU64(z);if x!=nil{return x}
   n,x=readU64(z);if x!=nil{return x}
   lim:=e.SourceSize;in:=f
   if op[0]==3{lim=pos;in=out}
   if off>lim || n>lim-off{return fmt.Errorf("copia fuera de rango")}
   r=io.NewSectionReader(in,off,n)
  case 2:
   n,err=readU64(z);if err!=nil{return err};r=z
  default:return fmt.Errorf("opcode inválido")
  }
  if n<=0 || n>e.TargetSize-pos{return fmt.Errorf("longitud inválida")}
  if _,err=out.Seek(pos,io.SeekStart);err!=nil{return err}
  left:=n
  for left>0{
   k:=int64(len(buf));if k>left{k=left}
   if _,err=io.ReadFull(r,buf[:int(k)]);err!=nil{return err}
   wrote,werr:=out.Write(buf[:int(k)]);if werr!=nil{return werr};if int64(wrote)!=k{return io.ErrShortWrite}
   left-=k
  }
  pos+=n
 }
 if err=out.Sync();err!=nil{return err}
 if err=out.Close();err!=nil{return err}
 return checkFile(dst,e.TargetSize,e.TargetSHA)
}
func install(iso,dlc,out string,progress func(string)) error {
 raw,err:=assets.ReadFile("manifest.json");if err!=nil{return err}
 var m Manifest
 if err=json.Unmarshal(raw,&m);err!=nil{return err}
 if m.Version!=version||m.Format!="LPCOPY03"||len(m.Entries)!=5{return fmt.Errorf("manifiesto inválido")}
 expected:=map[string]bool{"ISO":true,"DLC0":true,"DLC1":true,"DLC2":true,"DLC3":true}
 for _,e:=range m.Entries{
  if !expected[e.Key]||e.SourceSize<=0||e.TargetSize<=0||e.PatchSize<=0{return fmt.Errorf("entrada inválida")}
  delete(expected,e.Key)
 }
 if _,err=os.Stat(out);!os.IsNotExist(err){return fmt.Errorf("la carpeta de salida ya existe o es inaccesible: %s",out)}
 progress("Verificando originales")
 for _,e:=range m.Entries{if err=checkFile(source(e,iso,dlc),e.SourceSize,e.SourceSHA);err!=nil{return err}}
 pbp:=filepath.Join(dlc,"PARAM.PBP")
 if err=checkFile(pbp,-1,pbpHash);err!=nil{return err}
 parent:=filepath.Dir(out)
 if err=os.MkdirAll(parent,0755);err!=nil{return err}
 tmp,err:=os.MkdirTemp(parent,".lapucelle-");if err!=nil{return err};defer os.RemoveAll(tmp)
 dd:=filepath.Join(tmp,"ULJS00244");if err=os.Mkdir(dd,0755);err!=nil{return err}
 for _,e:=range m.Entries{
  progress("Aplicando "+e.Key)
  dst:=filepath.Join(dd,name(e.Key));if e.Key=="ISO"{dst=filepath.Join(tmp,name(e.Key))}
  blob,x:=assets.ReadFile("payload/"+e.Key+".gz");if x!=nil{return x}
  if x=replay(e,source(e,iso,dlc),dst,blob);x!=nil{return x}
 }
 pb,err:=os.ReadFile(pbp);if err!=nil{return err};if hashBytes(pb)!=pbpHash{return fmt.Errorf("PARAM.PBP cambió")}
 if err=os.WriteFile(filepath.Join(dd,"PARAM.PBP"),pb,0600);err!=nil{return err}
 if err=checkFile(filepath.Join(dd,"PARAM.PBP"),-1,pbpHash);err!=nil{return err}
 if err=os.WriteFile(filepath.Join(tmp,"QA.json"),raw,0644);err!=nil{return err}
 if _,err=os.Stat(out);!os.IsNotExist(err){return fmt.Errorf("la carpeta de salida ya existe")}
 if err=os.Rename(tmp,out);err!=nil{return err}
 progress("Cinco destinos SHA-256 verificados; PARAM.PBP intacto")
 return nil
}
