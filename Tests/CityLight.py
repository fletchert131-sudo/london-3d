"""Check packed City lighting and the scope of the street-tree changes."""
from pathlib import Path
import json
import numpy as np

d = Path("Model")
field = np.fromfile(d/"city-light.bin", "u1").reshape(12, 320, 320, 4)
atlas = np.fromfile(d/"plane.bin", "u1").reshape(1024, 1024, 4)
centres = np.fromfile(d/"crowns.bin", "<f4").reshape(1366,4)
trees = np.asarray(json.loads((d/"map.json").read_bytes())["trees"])
active = np.flatnonzero(centres[:,3] > 0)
assert np.isfinite(centres).all() and len(active) == 84
assert np.linalg.norm(centres[active,:2]-trees[active],axis=1).max() < .55
assert (centres[active,3] > 1.8).all() and (centres[active,3] < 4.6).all()
assert (centres[centres[:,3] <= 0] == 0).all()
for y in (0,512):
    for x in (0,512):
        tile = atlas[y:y+512,x:x+512]
        assert .18 < tile[...,0].mean()/255 < .38
        assert not tile[tile[...,0] == 0].any()
assert (field.max(axis=(0,1,2)) > 185).all()
assert field[-1,...,2].mean() > field[0,...,2].mean() * 2
assert np.count_nonzero(field[...,0] != field[...,1]) > 200_000
assert field[2,...,3].mean() > field[11,...,3].mean()
print("Sky, bounce at two sun positions, canopy and four spray textures passed")

# Count every material-41 face, independent of the generator's map filter.
tags = np.memmap(d/"city.tags.bin", "<u4", mode="r")
f = np.flatnonzero(((tags&255)==41) & (((tags>>8)&65535)<65521))
ind = np.empty((len(f),3),dtype="<u4")
patch = np.fromfile(d/"canopy.bin","<u4").reshape(-1,7)
vid = patch[:,0]
assert 0 < len(vid) == len(np.unique(vid)) <= 61136
edges = 3*f[:,None]+np.arange(3)
offset = 0
total = 0
for suffix in ("faces","more","last"):
    part = np.memmap(d/("city."+suffix+".bin"),"<u4",mode="r")
    inside = (edges>=offset)&(edges<offset+len(part))
    ind[inside] = part[edges[inside]-offset]
    total += np.isin(part,vid).sum()
    offset += len(part)
assert offset == 3*len(tags) and total == len(vid)
def xyz(v):
    out = np.empty((*v.shape,3),dtype="<f4")
    offset = 0
    for file in ("city.bin","city.xyz.bin","city.end.bin"):
        points = np.memmap(d/file,"<f4",mode="r",offset=16 if file=="city.bin" else 0).reshape(-1,3)
        inside = (v>=offset)&(v<offset+len(points))
        out[inside] = points[v[inside]-offset]
        offset += len(points)
    assert np.max(v) < offset
    return out

a = xyz(ind[:,0])
box = (np.abs(a[:,:2]-[128,320])<310).all(axis=1)
local = box & (a[:,2]<23)
assert local.sum() == 30568 and (box & ~local).sum() == 3194
c = centres[((tags[f[local]]>>8)&65535)//48]
assert (np.linalg.norm(a[local]-c[:,:3],axis=1)<2.2*c[:,3]).all()
assert np.isin(vid,ind[local,1:]).all()
old = patch[:,1:4].view("<f4")
new = patch[:,4:].view("<f4")
assert np.array_equal(old,xyz(vid))
assert (new[:,2]>2).all() and (np.linalg.norm(old-new,axis=1)<3.5).all()
triangles = xyz(ind[local])
order = np.argsort(vid)
which = np.searchsorted(vid[order],ind[local]).clip(max=len(vid)-1)
ids = order[which]
edit = vid[ids]==ind[local]
triangles[edit] = new[ids[edit]]
areas = np.linalg.norm(np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0]),axis=1)
assert np.min(areas) > 1e-5
print(len(active), "crowns,",len(vid),"single-use tips,",local.sum(),"sprays,", (box&~local).sum(),"rooftop sprays excluded")

# Check the shipped positions, including reused tree IDs. A single exposed
# edge of an old leaf carrier must be at most the terminal twig radius
# from the corresponding tip in the replacement timber.
member = d / "Outer/merchants-00.bin"
_, nv, nf, _ = np.fromfile(member, "<u4", count=4).tolist()
stem = np.memmap(member, "<f4", "r", offset=16, shape=(nv, 3))
index = np.memmap(member, "<u4", "r", offset=16+nv*12, shape=(nf, 3))
mat = np.memmap(member, "<u4", "r", offset=16+nv*12+nf*12, shape=(nf,))
wood = (mat & 255) == 69
wood_ids = (mat[wood] >> 8) & 65535
assert np.array_equal(np.unique(wood_ids), active)
order = np.argsort(wood_ids)
caps = index[wood][:, 2]
tree_keys = wood_ids[order]
anchors = ((tags[f[local]] >> 8) & 65535) // 48
worst = 0.0
for tree in active:
    first, last = np.searchsorted(tree_keys, (tree, tree+1))
    # Caps end with a centre vertex. Limit the search to that vertex.
    tips = np.unique(stem[caps[order[first:last]]], axis=0)
    bases = np.unique(a[local][anchors == tree], axis=0)
    for part in np.array_split(bases, 4):
        q = part[:, None, :] - tips
        worst = max(worst, np.einsum("ijk,ijk->ij", q, q).min(axis=1).max()**.5)
print("Largest gap from a spray base to the timber",round(worst*1000,3),"mm")
assert worst < .005
