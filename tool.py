# Created and owned by Shoukhin.
"""Small trusted-directory JSON state envelope with atomic replacement."""
import argparse,hashlib,hmac,json,os,stat,tempfile
from pathlib import Path
MAX_BYTES=1024*1024
def pairs(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError("duplicate JSON key")
        d[k]=v
    return d
def reject(_):raise ValueError("nonfinite JSON number")
def decode(data):
    if len(data)>MAX_BYTES:raise ValueError("state size limit exceeded")
    return json.loads(data.decode("utf-8"),object_pairs_hook=pairs,parse_constant=reject)
def canonical(value):
    try:return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("utf-8")
    except (TypeError,ValueError,RecursionError) as e:raise ValueError("invalid JSON document") from e
def check_path(p,required):
    try:s=p.lstat()
    except FileNotFoundError:
        if required:raise
        return
    if not stat.S_ISREG(s.st_mode) or getattr(s,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400):
        raise ValueError("regular non-reparse state file required")
def bounded_read(p):
    check_path(p,True)
    with p.open("rb") as f:raw=f.read(MAX_BYTES+1)
    return decode(raw)
def write(path,value):
    p=Path(path).absolute();check_path(p,False)
    payload=canonical(value);checksum=hashlib.sha256(payload).hexdigest()
    raw=canonical({"version":1,"sha256":checksum,"document":value})+b"\n"
    if len(raw)>MAX_BYTES:raise ValueError("state size limit exceeded")
    # Round-trip ensures serialized JSON is valid and does not collapse keys.
    if canonical(decode(raw)["document"])!=payload:raise ValueError("noncanonical state")
    fd,name=tempfile.mkstemp(prefix=".state-",suffix=".tmp",dir=p.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(raw);f.flush();os.fsync(f.fileno())
        check_path(p,False)
        os.replace(name,p)
    finally:
        try:os.unlink(name)
        except FileNotFoundError:pass
    synced=False
    if os.name=="posix":
        try:
            dfd=os.open(p.parent,os.O_RDONLY|getattr(os,"O_DIRECTORY",0))
            try:os.fsync(dfd);synced=True
            finally:os.close(dfd)
        except OSError:pass
    return {"sha256":checksum,"encoded_bytes":len(raw),"directory_synced":synced}
def read(path):
    env=bounded_read(Path(path))
    if not isinstance(env,dict) or set(env)!={"version","sha256","document"} or type(env["version"]) is not int or env["version"]!=1 or not isinstance(env["sha256"],str) or len(env["sha256"])!=64 or any(c not in "0123456789abcdef" for c in env["sha256"]):
        raise ValueError("invalid state envelope")
    expected=hashlib.sha256(canonical(env["document"])).hexdigest()
    if not hmac.compare_digest(env["sha256"],expected):raise ValueError("checksum mismatch")
    return env["document"]
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="action",required=True)
    w=s.add_parser("write");w.add_argument("state");w.add_argument("input")
    r=s.add_parser("read");r.add_argument("state")
    a=p.parse_args()
    try:
        if a.action=="write":
            with open(a.input,"rb") as f:value=decode(f.read(MAX_BYTES+1))
            result=write(a.state,value)
        else:result={"document":read(a.state)}
        print(json.dumps(result,indent=2,ensure_ascii=True,allow_nan=False))
    except (OSError,ValueError,RecursionError,TypeError):p.error("state operation refused")
if __name__=="__main__":main()
