"""Balanced phrase captions with measured sentence durations; not word alignment."""
import math
from functools import lru_cache

def split_caption(text, duration, limit=100, minimum=1.2):
    words=text.split(); total=len(' '.join(words))
    # Balance whole sentences instead of leaving a one-word tail after 100 chars.
    count=max(1,math.ceil(total/90))
    count=min(count,max(1,int(duration/minimum)))
    target=total/count
    @lru_cache(None)
    def solve(start,left):
        if left==0:return (0,[]) if start==len(words) else (float('inf'),[])
        best=(float('inf'),[])
        for end in range(start+1,len(words)+1):
            part=' '.join(words[start:end]); size=len(part)
            if size>limit:break
            if left>1 and end==len(words):continue
            if size<18 and count>1:continue
            rest,parts=solve(end,left-1)
            boundary=0 if end==len(words) or words[end-1][-1:] in ',;:—' else 35
            if end<len(words) and words[end].lower() in ['and','but','because','while','which','so','rather']:boundary=5
            cost=(size-target)**2+boundary+rest
            if cost<best[0]:best=(cost,[part]+parts)
        return best
    _,parts=solve(0,count)
    if not parts:raise ValueError(('Cannot segment caption',text,duration))
    mass=sum(map(len,parts)); result=[]; start=0
    for part in parts:
        end=start+duration*len(part)/mass
        result.append(dict(start=start,end=end,text=part));start=end
    if any(c['end']-c['start']<minimum-1e-6 for c in result):
        raise ValueError(('Caption shorter than minimum',text,duration,result))
    return result
