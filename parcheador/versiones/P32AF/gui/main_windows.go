//go:build windows

package main
import (
 "fmt"
 "os"
 "path/filepath"
 "runtime"
 "syscall"
 "unsafe"
)
var user32=syscall.NewLazyDLL("user32.dll")
var shell32=syscall.NewLazyDLL("shell32.dll")
var ole32=syscall.NewLazyDLL("ole32.dll")
var comdlg32=syscall.NewLazyDLL("comdlg32.dll")
var messageBox=user32.NewProc("MessageBoxW")
var getOpen=comdlg32.NewProc("GetOpenFileNameW")
var dlgError=comdlg32.NewProc("CommDlgExtendedError")
var browse=shell32.NewProc("SHBrowseForFolderW")
var getPath=shell32.NewProc("SHGetPathFromIDListW")
var coInit=ole32.NewProc("CoInitializeEx")
var coUninit=ole32.NewProc("CoUninitialize")
var coFree=ole32.NewProc("CoTaskMemFree")
func u(s string)*uint16{p,e:=syscall.UTF16PtrFromString(s);if e!=nil{panic(e)};return p}
func msg(s string,flags uintptr)uintptr{r,_,_:=messageBox.Call(0,uintptr(unsafe.Pointer(u(s))),uintptr(unsafe.Pointer(u("La Pucelle: Ragnarok — P32AF"))),flags);return r}
type ofn struct{
 Size uint32
 Owner,Instance uintptr
 Filter,CustomFilter *uint16
 MaxCustom,FilterIndex uint32
 File *uint16
 MaxFile uint32
 FileTitle *uint16
 MaxFileTitle uint32
 InitialDir,Title *uint16
 Flags uint32
 FileOffset,FileExtension uint16
 DefExt *uint16
 CustomData,Hook uintptr
 TemplateName *uint16
 Reserved uintptr
 Reserved2,FlagsEx uint32
}
func chooseISO()(string,error){
 filter:=[]uint16{'I','S','O',' ','j','a','p','o','n','e','s','a',' ', '(', '*','.','i','s','o',')',0,'*','.','i','s','o',0,0}
 buf:=make([]uint16,32768)
 o:=ofn{Size:uint32(unsafe.Sizeof(ofn{})),Filter:&filter[0],FilterIndex:1,File:&buf[0],MaxFile:uint32(len(buf)),Title:u("Selecciona la ISO japonesa original de La Pucelle: Ragnarok"),Flags:0x00080000|0x00001000|0x00000800|0x00000008,DefExt:u("iso")}
 r,_,_:=getOpen.Call(uintptr(unsafe.Pointer(&o)))
 runtime.KeepAlive(filter);runtime.KeepAlive(buf);runtime.KeepAlive(o)
 if r==0{e,_,_:=dlgError.Call();if e!=0{return "",fmt.Errorf("error del explorador de archivos: 0x%x",e)};return "",nil}
 return syscall.UTF16ToString(buf),nil
}
type bi struct{
 Owner,Root uintptr
 Display,Title *uint16
 Flags uint32
 Callback,Param uintptr
 Image int32
}
func folder(title string)(string,error){
 display:=make([]uint16,260)
 b:=bi{Display:&display[0],Title:u(title),Flags:0x00000001|0x00000040|0x00000010}
 id,_,_:=browse.Call(uintptr(unsafe.Pointer(&b)));runtime.KeepAlive(b);runtime.KeepAlive(display)
 if id==0{return "",nil}
 defer coFree.Call(id)
 path:=make([]uint16,260)
 r,_,_:=getPath.Call(id,uintptr(unsafe.Pointer(&path[0])))
 if r==0{return "",fmt.Errorf("no se pudo obtener una ruta local de la carpeta")}
 return syscall.UTF16ToString(path),nil
}
func run()error{
 if len(os.Args)==4{return install(os.Args[1],os.Args[2],os.Args[3],func(string){})}
 if len(os.Args)!=1{return fmt.Errorf("uso opcional: parcheador.exe original.iso ULJS00244 salida")}
 runtime.LockOSThread();defer runtime.UnlockOSThread()
 h,_,_:=coInit.Call(0,2);if int32(h)<0{return fmt.Errorf("no se pudo inicializar COM: 0x%x",h)};defer coUninit.Call()
 if msg("Parche acumulativo experimental P32AF.\n\nSelecciona la ISO japonesa original, la carpeta ULJS00244 con los cuatro DLC originales y una carpeta de destino.\n\nLos originales no se modifican. No requiere Python ni versiones intermedias.\n\n¿Continuar?",0x00000001|0x00000040)!=1{return nil}
 iso,e:=chooseISO();if e!=nil||iso==""{return e}
 dlc,e:=folder("Selecciona ULJS00244 con DL_JP_00 a DL_JP_03 y PARAM.PBP originales");if e!=nil||dlc==""{return e}
 parent,e:=folder("Selecciona la carpeta donde se creará LaPucelle_P32AF_ES");if e!=nil||parent==""{return e}
 out:=filepath.Join(parent,"LaPucelle_P32AF_ES")
 if msg("ISO:\n"+iso+"\n\nDLC:\n"+dlc+"\n\nSalida:\n"+out+"\n\n¿Aplicar el parche? Se comprobarán todos los SHA-256.",0x00000001|0x00000040)!=1{return nil}
 if e=install(iso,dlc,out,func(string){});e!=nil{return e}
 msg("Parche aplicado y cinco archivos verificados.\n\n"+out+"\n\nCopia ULJS00244 a PSP/GAME del emulador.",0x00000040)
 return nil
}
func main(){if e:=run();e!=nil{msg("No se ha completado el parche:\n"+e.Error(),0x00000010);os.Exit(1)}}
