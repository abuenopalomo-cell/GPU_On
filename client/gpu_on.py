#!/usr/bin/env python3
import argparse, json, os, sys
import urllib.request, urllib.error

def request(base,path,token,method="GET",payload=None):
    data=None if payload is None else json.dumps(payload).encode()
    headers={"Accept":"application/json"}
    if data is not None: headers["Content-Type"]="application/json"
    if token: headers["Authorization"]="Bearer "+token
    req=urllib.request.Request(base.rstrip("/") + path,data=data,headers=headers,method=method)
    try:
        with urllib.request.urlopen(req,timeout=30) as response:
            print(json.dumps(json.loads(response.read()),indent=2,ensure_ascii=False))
    except urllib.error.HTTPError as e:
        print(e.read().decode(errors="replace"),file=sys.stderr); sys.exit(1)
    except urllib.error.URLError as e:
        print(f"No se pudo conectar: {e}",file=sys.stderr); sys.exit(1)

def main():
    p=argparse.ArgumentParser(description="GPU_On v0.2 client")
    p.add_argument("--url",default=os.getenv("GPU_ON_URL","http://127.0.0.1:8000"))
    p.add_argument("--token",default=os.getenv("GPU_ON_API_TOKEN",""))
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("info"); sub.add_parser("memory")
    a=sub.add_parser("alloc"); a.add_argument("mib",type=int)
    f=sub.add_parser("free"); f.add_argument("--mib",type=int)
    c=sub.add_parser("add"); c.add_argument("a",nargs="+",type=float); c.add_argument("--b",nargs="+",type=float,required=True)
    s=sub.add_parser("scale"); s.add_argument("a",nargs="+",type=float); s.add_argument("--factor",type=float,required=True)
    d=sub.add_parser("dot"); d.add_argument("a",nargs="+",type=float); d.add_argument("--b",nargs="+",type=float,required=True)
    m=sub.add_parser("matmul"); m.add_argument("--a",required=True,help="Matriz JSON, por ejemplo [[1,2],[3,4]]"); m.add_argument("--b",required=True,help="Matriz JSON, por ejemplo [[5,6],[7,8]]")
    x=p.parse_args()
    if x.cmd=="info": request(x.url,"/api/v1/info",x.token)
    elif x.cmd=="memory": request(x.url,"/api/v1/memory",x.token)
    elif x.cmd=="alloc": request(x.url,"/api/v1/memory/allocate",x.token,"POST",{"size_bytes":x.mib*1024*1024})
    elif x.cmd=="free": request(x.url,"/api/v1/memory/free",x.token,"POST",{"size_bytes":None if x.mib is None else x.mib*1024*1024})
    elif x.cmd=="add": request(x.url,"/api/v1/compute",x.token,"POST",{"operation":"vector_add","a":x.a,"b":x.b})
    elif x.cmd=="scale": request(x.url,"/api/v1/compute",x.token,"POST",{"operation":"vector_scale","a":x.a,"factor":x.factor})
    elif x.cmd=="dot": request(x.url,"/api/v1/compute",x.token,"POST",{"operation":"dot","a":x.a,"b":x.b})
    elif x.cmd=="matmul":
        try: payload={"a":json.loads(x.a),"b":json.loads(x.b)}
        except json.JSONDecodeError as e: p.error(f"matriz JSON no válida: {e}")
        request(x.url,"/api/v1/compute/matmul",x.token,"POST",payload)

if __name__=="__main__": main()
