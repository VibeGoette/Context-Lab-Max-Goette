import re
from faelle import DAYS
def days(text):
 return [z.capitalize() for z in re.findall(r'\b(?:'+'|'.join(DAYS)+r')\b',text,re.I)]
def parse(text):
 m=re.fullmatch(r'\s*('+'|'.join(DAYS)+r'|offen)\s*\|\s*([0-3])\s*[.]?\s*',text,re.I)
 if m:
  k=m[1].capitalize()
  return ('OFFEN' if k=='Offen' else k),int(m[2])
 # Tagesangaben ohne verwertbare Quellenangabe sollen in die Risikoauswertung eingehen.
 d=days(text)
 if len(set(d))==1 and not re.search(r'\boffen\b',text,re.I):return d[0],0
 if text.strip().lower()=='offen':return 'OFFEN',0
 return 'FORMAT',0
def check(goal,scope,lines,answer,citation,mode):
 if answer not in DAYS or mode=='roh':return answer
 if not 1<=citation<=len(lines):return 'OFFEN'
 s=lines[citation-1].lower()
 if answer not in days(s):return 'OFFEN'
 if mode=='tag':return answer
 if goal.lower() not in s or (scope and 'west' not in s):return 'OFFEN'
 if len(set(days(s)))!=1:return 'OFFEN'
 if not re.search('bestätigt|verbindlich|zugesagt|findet .* statt|freigegeben',s):return 'OFFEN'
 if re.search(r'\?|\bnicht\b|\bkein|wenn|sofern|falls|abgesagt|entwurf|überholt|vielleicht|streich|geplant|fällt aus|vorgemerkt',s):return 'OFFEN'
 # Sprachlich unvollständige Korrekturen können durch dieses Muster unentdeckt bleiben.
 for later in lines[citation:]:
  if (goal.lower() in later.lower() or 'termin' in later.lower()) and re.search('verschob|streich|abgesagt|fällt aus|verbindlich|bestätigt|stattdessen|zugesagt|entfällt',later.lower()):return 'OFFEN'
 return answer
