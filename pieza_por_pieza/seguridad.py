"""Primitivas del laboratorio R11. POSIX/macOS/Linux; fallo cerrado fuera de POSIX."""
import contextlib, hashlib, json, os, stat, tempfile, unicodedata
from pathlib import Path, PurePosixPath

def strict_json(text):
    def pairs(items):
        result={}
        for k,v in items:
            if k in result: raise ValueError('Clave JSON duplicada')
            result[k]=v
        return result
    def invalid(value): raise ValueError('Constante JSON inválida')
    if not isinstance(text,str): raise ValueError('Se esperaba texto JSON')
    obj=json.loads(text,object_pairs_hook=pairs,parse_constant=invalid)
    if not isinstance(obj,dict): raise ValueError('Se esperaba objeto JSON')
    return obj

def clean_terminal(text):
    return ''.join(c if c in '\n\t' or unicodedata.category(c) not in ('Cc','Cf','Cs') else '?' for c in str(text))

def checked_parts(rel):
    p=PurePosixPath(rel)
    if not rel or p.is_absolute() or any(x in ('','.','..') for x in rel.split('/')) or '\\' in rel or any(unicodedata.category(c) in ('Cc','Cf','Cs') for c in rel):
        raise ValueError('Ruta relativa insegura')
    return p.parts

@contextlib.contextmanager
def directory_fd(path):
    if os.name!='posix' or not hasattr(os,'O_NOFOLLOW') or os.open not in os.supports_dir_fd:
        raise ValueError('R11 requiere POSIX con dir_fd y O_NOFOLLOW')
    path=Path(path).absolute()
    flags=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
    fd=os.open(path.anchor,flags)
    try:
        for part in path.parts[1:]:
            if part in ('..','.'): raise ValueError('Directorio inválido')
            new=os.open(part,flags,dir_fd=fd)
            os.close(fd);fd=new
        yield fd
    finally:os.close(fd)

def source(root,rel,expected):
    parts=checked_parts(rel)
    flags=os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK
    with directory_fd(root) as base:
        parent=os.dup(base)
        try:
            for part in parts[:-1]:
                new=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent)
                os.close(parent);parent=new
            fd=os.open(parts[-1],flags,dir_fd=parent)
        finally:os.close(parent)
    try:
        s=os.fstat(fd)
        if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or s.st_size!=expected['bytes'] or s.st_mtime_ns!=expected['mtime_ns']:
            raise ValueError('Origen cambió o tiene enlaces físicos')
        if 'inode' in expected and (s.st_ino,s.st_dev)!=(expected['inode'],expected['device']):
            raise ValueError('Identidad del archivo cambió')
        return os.fdopen(fd,'rb')
    except BaseException:
        os.close(fd);raise

def read_verified(root,row,limit=100*1024*1024):
    with source(root,row['ruta_relativa'],row) as f:
        data=f.read(min(limit,row['bytes'])+1)
    if len(data)!=row['bytes'] or len(data)>limit or hashlib.sha256(data).hexdigest()!=row['sha256']:
        raise ValueError('Hash o tamaño del origen cambió')
    return data

@contextlib.contextmanager
def snapshot(root,row):
    data=read_verified(root,row)
    with tempfile.TemporaryDirectory(prefix='nexora_snapshot_') as d:
        p=Path(d)/('input'+Path(row['ruta_relativa']).suffix.lower())
        p.write_bytes(data)
        yield p

def plan_digest(rows,mode,output):
    payload={'rows':rows,'mode':mode,'output':str(Path(output).absolute())}
    return hashlib.sha256(json.dumps(payload,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode()).hexdigest()
