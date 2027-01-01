"""London plane spray atlas and crown measurements for the central lighting study."""
from pathlib import Path
from math import cos, sin, pi, sqrt
import json
import random

import numpy as np
from PIL import Image, ImageDraw

MODEL = Path(__file__).resolve().parents[1] / "Model"


def centres():
    # The original City trees each have 48 spray IDs. Later scenery can reuse
    # those IDs, so only measure sprays at the actual mapped stem.
    trees = np.array(json.loads((MODEL / "map.json").read_bytes())["trees"])
    def load(suffix, dtype, skip=0):
        return np.memmap(MODEL / ("city" + suffix + ".bin"), dtype, "r", offset=skip)
    tags = load(".tags", "<u4")
    leaves = np.where((tags & 255) == 41)[0]
    numbers = ((tags[leaves] >> 8) & 65535) // 48
    points = [load(s, "<f4", 16 if not s else 0).reshape(-1,3) for s in ("", ".xyz", ".end")]
    indices = [load(s, "<u4") for s in (".faces", ".more", ".last")]
    # Avoid a second full mesh in memory. Read exactly the three indexed
    # vertices per spray for the trees inside the field, including a margin.
    selected = np.flatnonzero((np.abs(trees - [128,320]) < 310).all(axis=1))
    keep = np.isin(numbers, selected)
    numbers = numbers[keep]
    loc = 3 * leaves[keep,None] + np.arange(3)
    def gather(parts, ids):
        a = np.empty(ids.shape + parts[0].shape[1:], dtype=parts[0].dtype)
        start = 0
        for part in parts:
            ok = (ids >= start) & (ids < start + len(part))
            a[ok] = part[ids[ok]-start]
            start += len(part)
        assert np.max(ids) < start
        return a
    vertices = gather(indices,loc)
    xyz = gather(points, vertices)
    out = np.zeros((1366,4), dtype="<f4")
    for i in selected:
        sprays = xyz[numbers == i]
        cloud = sprays[np.linalg.norm(sprays[:,0,:2]-trees[i],axis=1)<5].reshape(-1,3)
        if len(cloud)<90:
            continue
        c = cloud.mean(axis=0)
        radius = np.percentile(np.linalg.norm(cloud-c,axis=1),92)
        out[i] = [*c, radius]
    inside = (np.abs(xyz[:,0,:2]-[128,320])<310).all(axis=1) & (xyz[:,0,2]<23)
    ids = vertices[inside,1:].flatten()
    tips = xyz[inside,1:].reshape(-1,3)
    # Alter only unshared tips, never a fork, stem, roof or adjacent mesh.
    assert np.unique(ids).size == len(ids)
    assert sum(np.isin(part,ids).sum() for part in indices) == len(ids)
    trees = np.repeat(out[numbers[inside]],2,axis=0)
    c, r = trees[:,:3], trees[:,3:4]
    assert (r>0).all() and (np.linalg.norm(tips-c,axis=1)<1.8*r[:,0]).all()
    v = (tips-c)/r
    upright = (np.abs(c-[66,145,7]) < [37,38,6]).all(axis=1)
    # Shorten outriders progressively. The Fenchurch row has a more
    # upright habit. Leave the top leader and the lower branches intact.
    v[upright,:2] *= 1.17
    v[:,2] *= .94
    radius = np.linalg.norm(v,axis=1,keepdims=True)
    t = np.maximum(0, radius-.67)
    growth = .31+.027*np.sin(8*v[:,0:1]+5*v[:,1:2]+4*v[:,2:3])
    scale = np.minimum(1., (.67+growth*np.tanh(t/growth))/np.maximum(radius,.001))
    target = c + (tips-c)*scale
    target[:,2] = np.maximum(target[:,2], tips[:,2]-.96)
    keep = np.linalg.norm(tips-target,axis=1) > .015
    # Exact old positions guard against applying these deltas to another pack.
    buf = np.column_stack((ids[keep],tips[keep].view("<u4"),target[keep].view("<u4"))).astype("<u4")
    assert np.linalg.norm(target-tips,axis=1).max() < 3.5
    print(len(ids)//2, "sprays,", len(buf), "individual tip adjustments")
    buf.tofile(MODEL / "canopy.bin")
    return out


def atlas():
    # Red is coverage, green is pigment, blue separates bark and foliage.
    # Alpha carries the two halves of the folded leaf. All premultiplied.
    im = Image.new("RGBA",(1024,1024))
    for slot in range(4):
        tile = Image.new("RGBA",(1024,1024))
        draw = ImageDraw.Draw(tile)
        rng = random.Random(83819+slot)
        def step(a,angle,d):
            return a[0]+d*cos(angle),a[1]+d*sin(angle)
        def leaf(p,angle,r):
            light = rng.uniform(.34,.99)
            breadth = r*rng.uniform(.52,.96)
            mid = step(p,angle,r*.47)
            tip = step(p,angle,r)
            for side in (-1,1):
                def point(u,v):
                    return step(step(p,angle,u*r),angle+side*pi/2,v*breadth)
                # Three primary lobes, smaller basal lobe and serrated tips.
                edge = [p,point(.09,.26),point(.18,.25),point(.10,.48),point(.29,.37),
                        point(.35,.32),point(.39,.53),point(.44,.48),point(.62,.61),
                        point(.62,.42),point(.71,.38),point(.6,.22),point(.69,.17),
                        point(.85,.13),point(.82,.08),tip]
                draw.polygon(edge,fill=(255,int(248*light),int(189+42*light),194+side*47))
            if r>33:
                draw.line([p,mid,tip],fill=(255,216,216,213),width=1)
        # Branches finish in a rounded, asymmetric cluster. The triangle is
        # just a carrier. Keep its straight sides and cut end out of the shape.
        lean = (65,-44,-69,48)[slot]
        trunk=[(512,0)]
        for j in range(1,19):
            trunk.append((512+int((lean+57*sin(.37*j+slot))*j/18),37+j*49))
        wood=(255,32,15,99)
        for j,(a,b) in enumerate(zip(trunk,trunk[1:])):
            draw.line([a,b],fill=wood,width=max(3,12-j//2))
        for j in range(2,18):
            side=(-1)**j
            origin=trunk[j]
            extent=min(origin[1]*.46, 415*sqrt(max(0.,1.-((origin[1]-607.)/342.)**2)) if j>11 else 460)
            spread=max(22, extent-side*(origin[0]-512))*rng.uniform(.64,1.09)
            prev=origin
            angle0=rng.uniform(-.38,.64)
            for n in range(1,12):
                f=n/11
                q=(origin[0]+side*spread*f,origin[1]+(1.8+angle0)*spread*f*(.39-.30*f))
                draw.line([prev,q],fill=wood,width=max(2,6-n//2))
                prev=q
                if n<2 and j<6: continue
                for k in (-1,1):
                    angle=(0 if side>0 else pi)+side*(angle0+k*rng.uniform(.49,1.38))
                    tip=step(q,angle,rng.uniform(18,46))
                    draw.line([q,tip],fill=wood,width=2)
                    for f in (-.88,.84,-.24,.32,.12):
                        a=angle+f+rng.uniform(-.33,.33)
                        root=step(tip,a,rng.uniform(2,15))
                        draw.line([tip,root],fill=wood,width=1)
                        radius=rng.uniform(21,55)
                        # Keep the complete blade inside the model triangle.
                        if abs(root[0]-512)+radius*.82 < root[1]*.485 and root[1]+radius<996 and ((root[0]-512-lean)/431)**2+((root[1]-575)/394)**2 < 1. + .13*sin(root[0]*.043+slot):
                            leaf(root,a,radius)
        im.paste(tile.resize((512,512), Image.Resampling.NEAREST),
                 (512*(slot%2),512*(slot//2)))
    return im.tobytes()


if __name__ == "__main__":
    table = centres()
    assert np.isfinite(table).all()
    table.tofile(MODEL / "crowns.bin")
    (MODEL / "plane.bin").write_bytes(atlas())
    print("Measured crowns",int(np.count_nonzero(table[:,3])))
