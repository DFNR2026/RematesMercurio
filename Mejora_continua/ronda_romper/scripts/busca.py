import openpyxl,glob,sys,os
from pathlib import Path
M=Path.home()/'mnt/Mercurio'; fs=[f for f in glob.glob(str(M/'**/*.xlsx'),recursive=True) if '.venv' not in f]
for f in sorted(fs):
    try: wb=openpyxl.load_workbook(f,read_only=True)
    except Exception as e: continue
    for ws in wb:
        for r in ws.iter_rows(values_only=True):
            s=[str(x) for x in r if x is not None]
            for q in sys.argv[1:]:
                if q in s: print(q,'|',f.split('Mercurio/')[1][-80:],'|',ws.title,'|',s[:9])
