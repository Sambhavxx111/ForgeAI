"""Dependency-light lexical retrieval; replaceable with vector embeddings."""
from __future__ import annotations
import math,re
from collections import Counter
from forgeai.schemas import DocumentChunk
def tokens(value:str)->list[str]: return re.findall(r"[a-zA-Z0-9_]+",value.lower())
class LocalRetriever:
    def __init__(self,chunks:list[DocumentChunk]): self.chunks=chunks; self.docs=[Counter(tokens(c.text)) for c in chunks]; self.df=Counter(t for d in self.docs for t in d); self.n=len(chunks)
    def search(self, question:str, top_k:int=4, threshold:float=0.12)->list[DocumentChunk]:
        q=Counter(tokens(question)); scores=[]
        for c,d in zip(self.chunks,self.docs):
            dot=sum(q[t]*d[t]*math.log((self.n+1)/(self.df[t]+1)+1) for t in q); denom=math.sqrt(sum(v*v for v in q.values()))*math.sqrt(sum(v*v for v in d.values())) or 1
            # A question that explicitly names a source should retrieve it even
            # when its prose does not share enough lexical terms with the query.
            filename_terms=set(tokens(c.filename))
            scores.append(dot/denom + 0.5*len(set(q) & filename_terms))
        ranked=sorted(zip(scores,self.chunks),key=lambda x:x[0],reverse=True)
        return [c for score,c in ranked[:top_k] if score>=threshold]
