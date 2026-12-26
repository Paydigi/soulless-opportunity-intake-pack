"""Reproduction helper, not executed until verified Knolo dependencies are available."""
import json, os, pathlib, select, subprocess, sys, time
server,config,audit_dir=sys.argv[1:]
proc=subprocess.Popen([server,"--config",config],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=None)
buffer=b""
def send(method,params=None,id=None):
    msg={"jsonrpc":"2.0","method":method}
    if params is not None:msg["params"]=params
    if id is not None:msg["id"]=id
    proc.stdin.write((json.dumps(msg)+"\n").encode());proc.stdin.flush()
def recv(id):
    global buffer
    end=time.monotonic()+30
    while time.monotonic()<end:
        while b"\n" in buffer:
            line,buffer=buffer.split(b"\n",1)
            if not line.strip():continue
            data=json.loads(line)
            if data.get("id")==id:
                if "error" in data: raise RuntimeError(data["error"])
                return data["result"]
        ready,_,_=select.select([proc.stdout],[],[],max(0,end-time.monotonic()))
        if ready:
            chunk=os.read(proc.stdout.fileno(),65536)
            if not chunk:raise RuntimeError("MCP exited before response")
            buffer+=chunk
    raise TimeoutError("MCP response timed out")
try:
    send("initialize",{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"triage-review","version":"0.1.0"}},1)
    assert recv(1)["serverInfo"]["name"]=="knolo"
    send("notifications/initialized")
    send("tools/call",{"name":"knolo_search","arguments":{"query":"opportunity intake pack source authority settlement","imageIds":["skills"]}},2)
    result=recv(2)
    assert not result.get("isError")
    content=result["structuredContent"]
    assert content["hits"] and "skills"==content["hits"][0]["imageId"]
    receipt=content["receipts"][0]["receiptId"]
    assert receipt.startswith("qr_") and receipt.isidentifier()
    audit=pathlib.Path(audit_dir)/(receipt+".json")
    assert json.loads(audit.read_text())["version"]=="openclaw-knolo-query-v1"
    print(receipt)
finally:
    proc.terminate()
    try:proc.wait(timeout=5)
    except subprocess.TimeoutExpired:proc.kill();proc.wait()
