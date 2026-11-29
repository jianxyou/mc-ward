import sys, time
from huggingface_hub import snapshot_download
for r in sys.argv[1:]:
    t=time.time()
    p=snapshot_download(r)
    print('DONE', r, p, round(time.time()-t), 's', flush=True)
print('ALL_DL_DONE', flush=True)
