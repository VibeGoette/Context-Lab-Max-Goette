"""Neuberechnung, nur mit vorhandenen Daten. Nutzung in einer entpackten Kopie."""
from pathlib import Path
import subprocess,sys,os
root=Path(__file__).parent
if not (Path(os.environ.get('MWDIR',root/'daten'))/'dev/dialogues_001.json').is_file():sys.exit('Erst die Dialogdaten vorbereiten. Anleitung in README.md')
for command in ['multi.py','vergleich.py','archiv.py','lesen.py','transfer.py','journal.py --messung','durchlauf.py','altvergleich.py','pruefen.py']:
    subprocess.run([sys.executable,'-B',*command.split()],check=True,cwd=root)
