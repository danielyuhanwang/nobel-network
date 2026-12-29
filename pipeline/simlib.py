"""Similarity helpers: one mean-centred vector per laureate address."""
import json, numpy as np, igraph as ig, leidenalg as la
def load():
    z=np.load('corpus/emb.npz'); D=json.load(open('corpus/emb_docs.json')); C=json.load(open('corpus/chunks.json'))
    E,o=z['E'],z['owner']
    V=np.stack([E[o==i].mean(0) for i in range(len(D))]); V-=V.mean(0); V/=np.linalg.norm(V,axis=1,keepdims=True)
    return D,C,E,o,V
def knn(S,k):
    ed={}
    for i in range(len(S)):
        for j in np.argsort(-S[i])[1:k+1]:
            ed[tuple(sorted((i,int(j))))]=float(S[i,j])
    return ed
def leiden(n,ed,res,seed=0):
    g=ig.Graph(n=n,edges=list(ed)); 
    p=la.find_partition(g,la.RBConfigurationVertexPartition,weights=[max(w,1e-3) for w in ed.values()],resolution_parameter=res,seed=seed)
    return p.membership,p.modularity
