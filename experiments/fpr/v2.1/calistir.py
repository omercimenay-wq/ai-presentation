"""Kolları bağımsız süreçlerde çalıştırır. --is 1 tek süreçte sırayla çalışır."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS','LOKY_MAX_CPU_COUNT']:os.environ[k]='1'
import sys,argparse,traceback,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from karisim import SEN,SEEDS
from threadpoolctl import threadpool_limits

def run(job):
    name,root,out,seed,met,m=job
    ts=time.time()
    with threadpool_limits(1):
        if met in ('ornek','merkez'):
            from secim import experiment
        else:
            from rakip import experiment
        experiment(*job)
    return (name,seed,met,m,round(time.time()-ts,2))
def jobs(name,root,out,mode='tum'):
    for seed in SEEDS:
        if mode!='arac':
            for met,m in [('toplu',0),('kapi',0),('sirali',0),('tekrar',8),('tekrar',20)]:
                yield name,root,out,seed,met,m
        if mode!='ag':
            for m in (8,20):
                for kind in ('ornek','merkez'):yield name,root,out,seed,kind,m

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--data',type=Path,default=Path('veri'))
    p.add_argument('--out',type=Path,default=Path('ham'))
    p.add_argument('--is',dest='workers',type=int,default=4)
    p.add_argument('--kol',choices=['ag','arac','tum'],default='tum')
    p.add_argument('--senaryo',nargs='+',choices=SEN,default=SEN)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    for name in args.senaryo:
        print('BAŞLA',name,time.ctime(),flush=True)
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            fut=[]
            for j in jobs(name,args.data,args.out,args.kol):
                if not (args.out/f'{name}_{j[3]}_{j[4]}_{j[5]}.json').exists():fut.append(pool.submit(run,j))
            for f in as_completed(fut):print(f.result(),flush=True)
        print('BİTTİ',name,time.ctime(),flush=True)
