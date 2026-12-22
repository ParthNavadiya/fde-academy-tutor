"""A lightweight retrieval demonstration, not a trained embedding model."""
import math

def chunks(tokens, size=200, overlap=40):
    if not 0 <= overlap < size:
        raise ValueError("Require 0 <= overlap < size")
    result = []
    start = 0
    while start < len(tokens):
        result.append(tokens[start:start+size])
        if start+size >= len(tokens):
            break
        start += size-overlap
    return result

def cosine(a,b):
    if len(a) != len(b) or not a:
        raise ValueError("Vectors must have matching nonzero dimension")
    denom = math.sqrt(sum(x*x for x in a))*math.sqrt(sum(y*y for y in b))
    if denom == 0:
        raise ValueError("Zero vector")
    return sum(x*y for x,y in zip(a,b))/denom

def retrieve(query, docs, tenant, k=3):
    terms=set(query.lower().split())
    candidates = [(len(terms & set(d["text"].lower().split())), d)
                  for d in docs if d["tenant"]==tenant and d["active"]]
    return [d for score,d in sorted(candidates,key=lambda row:(-row[0],row[1]["id"]))[:k] if score>0]

if __name__ == "__main__":
    print(chunks(list(range(14)),6,2))
    print(round(cosine([1,0],[.8,.2]),3))
    docs=[{"id":"HR1","tenant":"A","active":False,"text":"leave 10 days"},
          {"id":"HR2","tenant":"A","active":True,"text":"leave 12 days"},
          {"id":"HR3","tenant":"B","active":True,"text":"leave 18 days"}]
    found=retrieve("leave",docs,"A")
    assert [d["id"] for d in found]==["HR2"]
    print("Authorized current evidence:",found)
