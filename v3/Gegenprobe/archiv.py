"""Verlustfreie Blöcke mit Bytezähler. Jeder Dialog ist einzeln abrufbar."""
import os,struct,json,hashlib,zlib
from pathlib import Path
from statistics import median
import zstandard as zs
from multi import DATA,ROOT,OUT,save
def read(part):
    expected=json.loads((ROOT/'alle_quellen.json').read_text())
    ds=[]
    for f,sha in sorted(expected.items()):
        if not f.startswith(part+'/'):continue
        obj=json.loads((DATA/f).read_text());assert obj['blob']==sha
        ds+=obj['dialogs']
    return ds
def select(ts,both):
    return [(j,who,t) for j,who,t,_ in ts if both or who=='USER']
def encode(msgs):
    assert msgs and all('\0' not in s and role in ('USER','SYSTEM') for j,role,s in msgs)
    for step,tag in [(2,b'u'),(1,b'a')]:
        if all(j==i*step and role==('SYSTEM' if j%2 else 'USER') for i,(j,role,s) in enumerate(msgs)):
            return tag+b'\0'.join(s.encode() for j,role,s in msgs)
    return b'x'+json.dumps(msgs,separators=(',',':'),ensure_ascii=False).encode()
def decode(raw):
    if raw[:1]==b'x':return list(map(tuple,json.loads(raw[1:])))
    assert raw[0:1] in (b'a',b'u')
    stride=1 if raw[:1]==b'a' else 2
    return [(i*stride,'SYSTEM' if i*stride%2 else 'USER',s.decode()) for i,s in enumerate(raw[1:].split(b'\0'))]
def dictionary():
    ds=sorted(read('dev'),key=lambda x:hashlib.sha256(x[0].encode()).digest())
    return zs.train_dictionary(16384,[encode(select(ts,False)) for _,ts in ds],threads=1)
def pack(records,dic):
    wc=zs.ZstdCompressor(level=19,dict_data=dic,write_content_size=False,write_dict_id=False,write_checksum=True)
    data=bytearray();index=bytearray()
    for msgs in records:
        data.extend(wc.compress(encode(msgs)))
        index.extend(struct.pack('<I',len(data)))
    header=struct.pack('<4sIII',b'CTX1',len(records),len(dic.as_bytes()),zlib.crc32(dic.as_bytes()))
    return header+dic.as_bytes()+bytes(index)+bytes(data)
class Archive:
    def __init__(self,blob):
        magic,self.n,size,crc=struct.unpack('<4sIII',blob[:16])
        assert magic==b'CTX1' and size<=len(blob)
        d=blob[16:16+size]
        assert zlib.crc32(d)==crc
        self.decoder=zs.ZstdDecompressor(dict_data=zs.ZstdCompressionDict(d))
        self.end=(0,)+struct.unpack_from('<'+'I'*self.n,blob,16+size)
        self.body=blob[16+size+4*self.n:]
        assert self.end[-1]==len(self.body)
    def get(self,i):
        if not 0<=i<self.n:raise IndexError
        a,b=self.end[i:i+2]
        return decode(self.decoder.decompress(self.body[a:b],max_output_size=2**20))
def main():
    dic=dictionary()
    results=[];sizes=[]
    for part in ('test','train','sgd'):
        ds=read(part)
        assert not set(x[0] for x in ds)&set(x[0] for x in read('dev'))
        for both in [False,True]:
            src=[select(ts,both) for name,ts in ds]
            binary=pack(src,dic)
            ar=Archive(binary);assert ar.n==len(ds)
            for i in reversed(range(len(src))):assert ar.get(i)==src[i]
            weights=[ar.end[i+1]-ar.end[i]+4 for i in range(len(ds))]
            cap=len(ds)*160
            tot=sum(weights)+len(dic.as_bytes())+16
            assert tot==len(binary)
            q=sum(1 for n in weights if n>160)
            res=dict(data=part,speakers='beide' if both else 'kunden',n=len(ds),turns=sum(map(len,src)),raw=sum(len(t.encode()) for seq in src for _,_,t in seq),total=tot,cap=cap,excess=tot-cap,over160=q,median=median(weights),max=max(weights),sha256=hashlib.sha256(binary).hexdigest())
            print(res)
            results.append(res)
            sizes.extend(dict(data=part,speakers=res['speakers'],id=name,compressed_and_index=w) for (name,_),w in zip(ds,weights))
    save('archiv.csv',results);save('groessen.csv',sizes)
if __name__=='__main__':main()
