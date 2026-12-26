"""AGSI: use AREAS['A26'], GROUPS[5], tables(), REQUESTS. Data files are UTF-8."""
import json
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parent
AREAS={f"A{row['id']:02d}":row for row in json.loads((ROOT/'areas_48.json').read_text('utf-8'))}
GROUPS={g:{'name':AREAS[f'A{6*g:02d}']['group'], 'functions':[key for key,row in AREAS.items() if row['group_id']==g]} for g in range(1,9)}
REQUESTS=json.loads((ROOT/'data_requests.json').read_text('utf-8'))

def tables():
    """Return functions, interview questions, actions and data needs at their own grain."""
    df=pd.DataFrame.from_dict(AREAS,orient='index').rename_axis('key').reset_index()
    def expand(key):
        t=df[['key','group','title','owner',key]].explode(key,ignore_index=True)
        t.insert(4,'sequence',t.groupby('key').cumcount()+1)
        return t
    return df.drop(columns=['questions','actions']),expand('questions'),expand('actions'),pd.DataFrame(REQUESTS)

if __name__=='__main__':
    print(dict(zip(['areas','questions','actions','requests'],map(len,tables()))))
