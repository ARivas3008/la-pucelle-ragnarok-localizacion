//go:build !windows

package main
import("fmt";"os")
func main(){
 if len(os.Args)!=4{fmt.Fprintln(os.Stderr,"uso: parcheador original.iso ULJS00244 salida");os.Exit(2)}
 if err:=install(os.Args[1],os.Args[2],os.Args[3],func(s string){fmt.Println(s)});err!=nil{fmt.Fprintln(os.Stderr,err);os.Exit(1)}
}
