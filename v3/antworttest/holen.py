"""Downloads public model files for reproduction only. Never imports an inference library."""
from quelle import D,P,get
import hashlib,urllib.request,sys,shutil
URLS={'t5tok.json':'Xenova/flan-t5-base/resolve/main/tokenizer.json','encoder_model_quantized.onnx':'Xenova/flan-t5-base/resolve/main/onnx/encoder_model_quantized.onnx','decoder_model_merged_quantized.onnx':'Xenova/flan-t5-base/resolve/main/onnx/decoder_model_merged_quantized.onnx','qwen.gguf':'Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf','minilm.onnx':'sentence-transformers/all-MiniLM-L6-v2/resolve/main/onnx/model.onnx','tokenizer.json':'sentence-transformers/all-MiniLM-L6-v2/resolve/main/tokenizer.json'}
if __name__=='__main__':
 get()
 sums={a.split('  ')[1]:a.split('  ')[0] for a in (P/'quellen.sha256').read_text().splitlines()}
 for name,url in URLS.items():
  if '--nur-daten' in sys.argv:continue
  if '--ohne-qwen' in sys.argv and name=='qwen.gguf':continue
  f=D/name
  if not f.exists():
   part=f.with_suffix('.download')
   with urllib.request.urlopen('https://huggingface.co/'+url,timeout=240) as r,open(part,'wb') as out:shutil.copyfileobj(r,out)
   assert hashlib.file_digest(open(part,'rb'),'sha256').hexdigest()==sums[name],name
   part.replace(f)
  assert hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()==sums[name],name
  print(name,'OK')
