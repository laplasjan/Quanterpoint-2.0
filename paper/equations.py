import matplotlib
matplotlib.use('Agg')
from matplotlib import mathtext, font_manager
from pathlib import Path
import json
matplotlib.rcParams['mathtext.fontset']='stix'
p=Path('output/math')
p.mkdir(exist_ok=True,parents=True)
i=0
for line in Path('paper/analysis.txt').read_text(encoding='utf-8').splitlines():
    if not line.startswith('= '):continue
    i+=1
    mathtext.math_to_image('$'+line[2:]+'$',p/f'{i}.png',prop=font_manager.FontProperties(size=14),dpi=420,color='#122D42')
print(i,'equations')