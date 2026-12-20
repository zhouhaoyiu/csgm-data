from pathlib import Path
import subprocess,sys
base=Path(__file__).resolve().parents[1]
(base/'figures').mkdir(exist_ok=True)
(base/'tables').mkdir(exist_ok=True)
def invoke(tool):
    subprocess.run([sys.executable,str(base/'analysis'/tool)],cwd=base,check=True)
invoke('verify.py')
for tool in ['tables.py','joint.py','plots.py']:invoke(tool)
refs=list((base/'expected'/'tables').glob('*.tex'))
assert len(refs)==10
for src in refs:
    text=(base/'tables'/src.name).read_text()
    assert text==src.read_text(),src.name
print('10 table bodies match. Figures 3–9 are in figures/. Open the workflow source for Fig. 1 in draw.io. Fig. 2 is supplied as a finished map.')
