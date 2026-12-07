package main
import (
 "bufio"
 "bytes"
 "compress/gzip"
 "crypto/sha256"
 "embed"
 "encoding/binary"
 "encoding/hex"
 "encoding/json"
 "errors"
 "fmt"
 "io"
 "os"
 "path/filepath"
 "strings"
)
//go:embed manifest.json payload/*.gz
var data embed.FS
type Entry struct { Key string `json:"key"`; Source string `json:"source"`; Target string `json:"target"`; SourceSize int64 `json:"source_size"`; TargetSize int64 `json:"target_size"`; SourceSHA string `json:"source_sha256"`; TargetSHA string `json:"target_sha256"`; PatchSHA string `json:"patch_sha256"` }
const paramHash="25f4966d083bd683cc92f845863ff5f77a1c744349709579db82b2f73dc2a9e1"
func digest(r io.Reader) (string,error) {h:=sha256.New();_,e:=io.Copy(h,r);return hex.EncodeToString(h.Sum(nil)),e}
func check(f *os.File, size int64, hash string) error {
 s,e:=f.Stat();if e!=nil{return e};if !s.Mode().IsRegular() || (size>=0 && s.Size()!=size){return errors.New("tamano o tipo de archivo incorrecto")}
 h,e:=digest(f);if e!=nil{return e};if h!=hash{return fmt.Errorf("SHA-256 incorrecto: %s",h)};_,e=f.Seek(0,0);return e
}
func readN(r io.Reader)(uint64,error){var n uint64;e:=binary.Read(r,binary.LittleEndian,&n);return n,e}
func apply(e Entry, source,dest string)error{
 in,err:=os.Open(source);if err!=nil{return err};defer in.Close()
 if err=check(in,e.SourceSize,e.SourceSHA);err!=nil{return fmt.Errorf("%s: %w",source,err)}
 blob,err:=data.ReadFile("payload/"+e.Key+".gz");if err!=nil{return err};if fmt.Sprintf("%x",sha256.Sum256(blob))!=e.PatchSHA{return errors.New("delta interno corrupto")}
 g,err:=gzip.NewReader(bytes.NewReader(blob));if err!=nil{return err};defer g.Close()
 r:=bufio.NewReader(g);magic:=make([]byte,8);if _,err=io.ReadFull(r,magic);err!=nil||string(magic)!="LPCOPY02"{return errors.New("cabecera delta invalida")}
 out,err:=os.OpenFile(dest,os.O_CREATE|os.O_EXCL|os.O_WRONLY,0600);if err!=nil{return err};defer out.Close()
 h:=sha256.New();w:=io.MultiWriter(out,h);var pos uint64
 for {
  op,err:=r.ReadByte();if err!=nil{return err}
  if op==0 {if pos!=uint64(e.TargetSize){return errors.New("tamano destino incorrecto")};if _,err=r.ReadByte();err!=io.EOF{return errors.New("delta con datos adicionales o checksum incorrecto")};break}
  var off,n uint64
  switch op {case 1:off,err=readN(r);if err!=nil{return err};n,err=readN(r);case 2:n,err=readN(r);default:return errors.New("opcode delta invalido")}
  if err!=nil{return err};if n==0||n>uint64(e.TargetSize)-pos{return errors.New("longitud delta fuera de rango")}
  if op==1 {if off>uint64(e.SourceSize)||n>uint64(e.SourceSize)-off{return errors.New("origen fuera de rango")};_,err=io.CopyN(w,io.NewSectionReader(in,int64(off),int64(n)),int64(n))}else{_,err=io.CopyN(w,r,int64(n))}
  if err!=nil{return err};pos+=n
 }
 if hex.EncodeToString(h.Sum(nil))!=e.TargetSHA{return errors.New("SHA-256 destino incorrecto")};if err=out.Sync();err!=nil{return err};return out.Close()
}
func run(args []string)error{
 if len(args)!=2&&len(args)!=3{return errors.New("Uso: Parcheador original.iso carpeta_nueva [carpeta_DLC_original_ULJS00244]")}
 src,dest:=args[0],filepath.Clean(args[1]);if _,e:=os.Lstat(dest);!os.IsNotExist(e){return errors.New("la carpeta destino debe ser nueva")}
 var entries []Entry;b,e:=data.ReadFile("manifest.json");if e!=nil{return e};if e=json.Unmarshal(b,&entries);e!=nil{return e};if len(entries)!=5{return errors.New("manifiesto invalido")}
 stage,e:=os.MkdirTemp(filepath.Dir(dest),".lapucelle-p29a-");if e!=nil{return e};defer os.RemoveAll(stage)
 fmt.Println("Verificando y parcheando ISO japonesa PSN...")
 if e=apply(entries[0],src,filepath.Join(stage,entries[0].Target));e!=nil{return e};fmt.Println("ISO: SHA-256 verificado.")
 if len(args)==3 {
  d:=filepath.Join(stage,"ULJS00244");if e=os.Mkdir(d,0700);e!=nil{return e}
  for _,a:=range entries[1:]{fmt.Println("Verificando",a.Source);if e=apply(a,filepath.Join(args[2],a.Source),filepath.Join(d,a.Target));e!=nil{return e}}
  f,e:=os.Open(filepath.Join(args[2],"PARAM.PBP"));if e!=nil{return e};defer f.Close();if e=check(f,-1,paramHash);e!=nil{return e};o,e:=os.OpenFile(filepath.Join(d,"PARAM.PBP"),os.O_CREATE|os.O_EXCL|os.O_WRONLY,0600);if e!=nil{return e};_,e=io.Copy(o,f);ce:=o.Close();if e!=nil{return e};if ce!=nil{return ce}
 }
 if _,e=os.Lstat(dest);!os.IsNotExist(e){return errors.New("el destino aparecio durante el proceso")}
 if e=os.Rename(stage,dest);e!=nil{return e}
 fmt.Println("Verificacion completada:",dest);fmt.Println("P29A experimental: ajuste de proporciones y margenes, conserva texto JP-ES. QA integral pendiente.");return nil
}
func ask(r *bufio.Reader,p string) string {fmt.Print(p);s,_:=r.ReadString('\n');return strings.Trim(strings.TrimSpace(s),"\"")}
func main(){a:=os.Args[1:];interactive:=len(a)==0;var r *bufio.Reader
 if interactive {r=bufio.NewReader(os.Stdin);fmt.Println("La Pucelle Ragnarok - JP a ES - P29A experimental");fmt.Println("Introduce rutas o arrastra archivos/carpetas a esta ventana.");a=[]string{ask(r,"ISO japonesa original: "),ask(r,"Carpeta nueva de salida: ")};if d:=ask(r,"Carpeta DLC original (Enter para omitir): ");d!=""{a=append(a,d)}}
 e:=run(a);if e!=nil{fmt.Fprintln(os.Stderr,"ERROR:",e)};if interactive{ask(r,"Pulsa Enter para cerrar. ")};if e!=nil{os.Exit(1)}
}
