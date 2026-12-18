"""Dependency-light lexical retrieval; replaceable with vector embeddings."""
from __future__ import annotations
import math,re
import os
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


class SemanticRetriever:
    """Optional sentence-transformers + FAISS retriever; imports stay lazy."""
    def __init__(self,chunks:list[DocumentChunk]):
        import faiss
        from sentence_transformers import SentenceTransformer
        self.chunks=chunks; self.model_name=os.getenv("FORGEAI_EMBEDDING_MODEL","all-MiniLM-L6-v2")
        self.model=SentenceTransformer(self.model_name)
        vectors=self.model.encode([c.text for c in chunks],normalize_embeddings=True)
        self.index=faiss.IndexFlatIP(vectors.shape[1]); self.index.add(vectors)
    def search(self,question:str,top_k:int=4,threshold:float=0.12)->list[DocumentChunk]:
        vector=self.model.encode([question],normalize_embeddings=True)
        scores,indices=self.index.search(vector,min(top_k,len(self.chunks)))
        return [self.chunks[i] for score,i in zip(scores[0],indices[0]) if i>=0 and score>=threshold]


def build_retriever(chunks:list[DocumentChunk]):
    if os.getenv("FORGEAI_RETRIEVAL_MODE", "lexical").lower()=="semantic":
        try:
            retriever=SemanticRetriever(chunks)
            return retriever,"sentence-transformers-faiss",retriever.model_name
        except Exception:
            pass
    return LocalRetriever(chunks),"local-tfidf","local-tfidf"
