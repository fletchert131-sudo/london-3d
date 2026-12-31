// Physical glazing shares a reference frame across the sashes of each unit.
// Each layer is a separate depth intersection with premultiplied coverage.
struct Shop { float4 place, size; };
struct CourseField {
    ushort nearest[4480*1800];
    float4 axes[65536];
};

__attribute__((noinline)) Finish shopGlass(float3 p,float3 n,float3 d,float fp,uint id,
        device const Shop &unit,texture2d_array<float> atlas,thread const Day &l) {
    constexpr sampler room(coord::normalized, s_address::repeat, t_address::clamp_to_edge,
                           filter::linear,mip_filter::linear);
    float4 frame=unit.place;
    float4 dims=unit.size;
    // An outer shop's stable design number travels with the room. Original
    // central records and earlier packs contain only the two low flag bits.
    if (id >= 26000u && id < 48000u && dims.w >= 4.) {
        uint code=uint(dims.w);
        id=code >> 2;
        dims.w=float(code & 3u);
    }
    float front=dot(p.xy-frame.xy,frame.zw);
    float skew=dot(d.xy,frame.zw);
    float nv=max(.165,abs(dot(d,n)));
    float2 slope=float2(skew,-d.z)/nv;
    float width=clamp(dims.x*1.08,4.95,7.63);
    float height=clamp(dims.y,2.98,4.2);
    float2 pos=float2(front,height+.19-p.z);
    float2 scale=1./float2(width,height);
    float variation=rand(id+7u);
    float2 centre=float2(.5+.29*(variation-.5),0.);
    if(dims.w>1.5) {
        // Private treatment rooms have an etched panel, a glazed transom,
        // and a row of dark framed drawings on the wall behind it.
        float2 uv=pos+slope*1.56;
        float frost=smoothstep(.018,.04,abs(p.z-1.64))*step(p.z,1.83);
        float3 paper=float3(.77,.695,.552);
        float2 cell=float2(fract(uv.x/.57)-.5,uv.y-1.45);
        float2 edge=abs(cell)*float2(.57,1.);
        float gap=max(edge.x-.195,edge.y-.296);
        float3 art=float3(.151,.141,.136);
        if (gap<.042) {
            float2 leaf=cell*float2(4.,5.);
            float variant=hash(float2(floor(uv.x/.57),.5),id);
            float theta=atan2(leaf.y,leaf.x);
            float shape=.686+.226*cos((3.+floor(variant*6.))*theta+9.*variant);
            float pattern=min(abs(length(leaf)-shape),abs(length(leaf)-.32)*.79);
            if(variant>.66) pattern=min(pattern,abs(abs(leaf.x)+abs(leaf.y)-.99)*.84);
            art=gap<0. ? mix(float3(.021,.025,.023),paper,smoothstep(.018,.071,pattern)) : float3(.026);
        }
        float3 shade=mix(art,float3(.307,.378,.374)*(.93+.14*hash(p.xy*97.)),frost);
        float warm=exp(-.9*abs(uv.y-.35));
        return Finish{float3(.027,.047,.049),shade*float3(.82,.73,.61)*(.246+.59*warm),.156,.29};
    }
    float deep=dims.w>.5? .56:1.;
    uint slice=uint(dims.z)*3u;
    float lod=clamp(log2(max(.72,fp*139.)),0.,6.);
    float2 rear=pos+slope*(deep*2.48);
    float4 wall=atlas.sample(room,rear*scale+centre,slice+2u,level(lod+.32));
    float4 counter=atlas.sample(room,(pos+slope*(deep*1.04))*scale+centre,slice+1u,level(lod+.14));
    float4 cabinet=atlas.sample(room,(pos+slope*(deep*.29))*scale+centre,slice,level(lod));
    // Steeply oblique rays meet a side return instead of carrying the shelf across a party wall.
    float edge=dims.x*.5+.13;
    float end=smoothstep(edge,edge+1.23,abs(rear.x));
    float corner=smoothstep(edge-.42,edge+.28,abs(front));
    float3 joinery=mix(float3(.109,.083,.07),float3(.282,.181,.099),variation);
    float3 back=mix(wall.rgb,joinery,.79*end);
    float3 inside=counter.rgb+(1.-counter.a)*back;
    inside=cabinet.rgb+(1.-cabinet.a)*inside;
    float3 linear=inside*inside;
    float3 tint=mix(float3(.83,.902,.943),float3(1.,.78,.618),rand(id*13u));
    float opacity=(1.-.51*corner)*(.48+.52*smoothstep(.08,.46,nv));
    float worklight=(.454+.281*variation)*(1.+.042*l.dusk);
    if(l.night>.5 && variation<.28) worklight*=.23;
    float3 glow=linear*tint*worklight*opacity;
    glow+=smoothstep(.69,.985,inside)*float3(.395,.291,.166)*opacity;
    float haze=1.-smoothstep(.03,.139,fp);
    float3 body=float3(.023,.038,.043)*(.81+.37*variation);
    float gloss=(.135+.113*rand(id))*mix(.58,1.,haze);
    return Finish{body,glow,dims.w>.5?.011:gloss,.135};
}

inline int streetCell(float2 p) {
    int2 i=clamp(int2((p+float2(7520.,1872.))*.5),int2(0),int2(4479,1799));
    return i.x+i.y*4480;
}

// Reinstatements run along the road. Pick the course at the centre of a cut
// once for the whole patch so a turn in the 2 m field cannot shear a casting.
inline void streetRepair(thread float3 &a,thread float &glass,float2 p,float footprint,float4 g,
        bool district,float4 route,Face face,device const CourseField &courses) {
    float2 site=floor(p/5.6);
    float pick=hash(site,121u);
    if(pick>.56) return;
    float4 jitter=fract(pick*float4(173.,307.,79.,113.))-.5;
    float2 centre=(site+.5)*5.6+1.19*jitter.xy;
    float2 span=float2(1.238,.625)+float2(1.12,.385)*jitter.zw;
    // The two triangles in each outer road ribbon share the A-C diagonal.
    // Leave room for the mitre, the kerb and the break in paint at approaches.
    float2 offset;
    float room;
    if(district) {
        float2 diagonal=face.c.xy-face.a.xy;
        offset=centre-.5*(face.a.xy+face.c.xy);
        float ends=face.b.w>=39000. ? 2.9 : .32;
        room=.5*abs(dot(diagonal,route.xy))-abs(dot(offset,route.xy))-span.x-ends;
        route.w=.5*abs(dot(diagonal,float2(-route.y,route.x)));
    } else {
        route=courses.axes[courses.nearest[streetCell(centre)]];
        offset=centre;
        room=4.;
    }
    float2 along=route.xy,across=float2(-along.y,along.x);
    float margin=abs(dot(offset,across)-(district?0.:route.z));
    room=min(room,route.w-margin-span.y);
    if(room<.22) return;
    float2 local=float2(dot(p-centre,along),dot(p-centre,across));
    float2 d=abs(local)-span;
    float sd=max(d.x,d.y)+.081*(g.w-.5)+.019*(g.x-.5)+.029*g.z;
    float w=clamp(footprint*.56,.003,.13);
    float strength=smoothstep(.22,.59,room)*(1.-smoothstep(.17,.51,footprint));
    float patch=1.-smoothstep(-w,w,sd);
    float seal=(1.-smoothstep(.009-w,.025+w,abs(sd)))*min(1.,.021/w);
    float age=.177+.13*jitter.y+.091*(g.y-.5);
    a*=1.-strength*(age*patch+(.28+.31*(g.w-.5))*seal);
    a+=float3(.029,.028,.026)*strength*patch*g.z;

    // A minority of repairs surround a flush, two-part iron cover. Resolve
    // the joint, lifting eyes and raised chevrons only while they span pixels.
    float box=max(abs(local.x),abs(local.y));
    if(pick<.154 && box<.47 && footprint<.12) {
        // Two triangular leaves sit inside a rounded frame. Keep the
        // recessed lifting eyes clear of the raised anti-slip pattern.
        box=min(box,.278)+length(max(abs(local)-.278,0.));
        float fine=min(1.,.013/w);
        float rim=1.-smoothstep(.006-w,.013+w,abs(box-.321));
        float lid=1.-smoothstep(.302-w,.302+w,box);
        float diagonal=(local.x-local.y)*.7071;
        float split=1.-smoothstep(.004-w,.009+w,abs(diagonal));
        float2 leaf=local*(2.*step(0.,diagonal)-1.);
        float2 key=abs(leaf-float2(.173,-.164));
        float eye=1.-smoothstep(-w,w,max(key.x-.038,key.y-.012));
        float recess=length(float2(max(0.,key.x-.039),key.y));
        float well=1.-smoothstep(.028-w,.037+w,recess);
        float2 tooth=fract(leaf*float2(15.,21.))-.5;
        float slope=tooth.y-.851*abs(tooth.x)+.13;
        float ridge=(1.-smoothstep(.055,.17,abs(slope)))*(1.-smoothstep(.298,.422,abs(tooth.x)));
        float lip=.86+.52*smoothstep(-.09,.07,slope);
        float relief=(ridge*lip-.153)*(1.-smoothstep(.008,.024,footprint));
        float casting=.68+.34*(g.x-.5)+.24*(g.w-.5)+.14*jitter.x;
        casting+=.49*relief*(1.-well);
        casting=mix(casting,.44,fine*well);
        casting=mix(casting,.091,fine*max(split,eye));
        float iron=mix(.32+.62*rim*min(1.,.018/w),casting,lid);
        float mask=strength*(1.-smoothstep(.347-w,.347+w,box))*(1.-smoothstep(.053,.12,footprint));
        float3 oxide=mix(float3(.079,.078,.075),float3(.113,.082,.061),saturate(g.y+.63*jitter.y));
        a=mix(a,oxide*iron,mask);
        glass*=1.-.28*mask;
    }
}

// The aggregate and long-wave samples are shared by asphalt, paint and stone.
__attribute__((noinline)) Finish streetFinish(float3 p,float fp,float nv,thread int &m,uint id, Face face,
        device const CourseField &courses,texture2d<float> atlas,thread const Day &l) {
    constexpr sampler grain(coord::normalized,address::repeat,filter::linear,mip_filter::linear);
    // Test the face itself. Distance rounding at the other side of town can
    // shift a hit across several layers of paint. Keep the original City intact.
    bool core = (p.x>=-7490. && p.x<=-3570. && p.y>=-1850. && p.y<=1710.) ||
                (p.x>=-4070. && p.x<=-2150. && p.y>=420. && p.y<=1710.) ||
                (p.x>=-3570. && p.x<=-1390. && p.y>=-1660. && p.y<=784.) ||
                (p.x>=-1390. && p.x<=1390. && p.y>=-1435. && p.y<=1445.);
    // Streets restored from the atlas cross the clipped early districts.
    // Their asphalt sits 110 mm above the original approach layer.
    bool restored=face.a.z>.25555 && face.a.z<.26127;
    bool district = m==104 && id>=21000u && id<57000u &&
                    (restored || (!core && face.a.z>.14555 && face.a.z<.15127));
    // Encoded only on non-marked surfaces in the outer street mesh.
    // Keep the packed collision class. Apply the visible surface to both
    // the base finish and the downstream lamp and reflection passes.
    uint surface=0u;
    if ((m==104 || m==105) && id>=62500u && id<65388u &&
        ((face.a.z>.1079 && face.a.z<.1485) || (face.a.z>.2532 && face.a.z<.2537)) && face.a.z==face.c.z) {
        surface=1u+(id-62500u)/361u;
        id=61000u+(id-62500u)%361u;
        m=surface==1u ? 104 : 105;
    }
    bool bridge=(id==60613u || id==60615u);
    bool keyed=(id>=61000u && id<=61360u) || bridge;
    uint road=(!core || keyed) ? 0u : courses.nearest[streetCell(p.xy)];
    float4 route=courses.axes[road];
    float2 tangent=road?route.xy:float2(1.,0.);
    if(keyed) {
        float theta=bridge?1.54580:float(id-61000u)*.00872664626;
        tangent=float2(cos(theta),sin(theta));
    }
    float toEnd=100.;
    uint style=0u;
    if(district) {
        float theta=float((id-21000u)%1800u)*.001745329252;
        style=((id-21000u)/1800u)%10u;
        tangent=float2(cos(theta),sin(theta));
        float2 normal=float2(-tangent.y,tangent.x);
        float2 a=face.a.xy,b=face.b.xy,c=face.c.xy;
        float2 centre=.5*(a+b);
        route=float4(tangent,dot(centre,normal),abs(dot(a-b,normal))*.5);
        // The short South Lambeth Road taper has two square ends and
        // unequal widths. Both triangle orders recover the same two
        // widths, keeping the paint continuous through the diagonal.
        if(abs(face.a.z-.15069)<.000002) {
            normal=normalize(b-a);
            tangent=float2(normal.y,-normal.x);
            float2 delta=c-centre;
            float fraction=saturate(dot(p.xy-centre,tangent)/dot(delta,tangent));
            float halfWidth=mix(.5*length(a-b),abs(dot(delta,normal)),fraction);
            if(tangent.y<0.) { tangent=-tangent; normal=-normal; }
            route=float4(tangent,dot(centre,normal),halfWidth);
        }
        if (id>=39000u) {
            // At a capped junction both transverse vertices are at the
            // endpoint. Use the diagonal, which both triangles share, so
            // the signed end distances agree across the whole carriageway.
            float2 ends=float2(dot(p.xy-a,tangent),dot(p.xy-c,tangent));
            float level=(face.a.z-(restored?.2557:.1457))/.0017;
            float flag=level-round(level);
            toEnd=flag>.18 ? -min(ends.x,ends.y) : flag>.05 ? max(ends.x,ends.y) :
                         min(abs(ends.x),abs(ends.y));
            if(abs(face.a.z-.15071)<.000002) {
                // Only the east side opens into Stockwell Terrace.
                float across=dot(p.xy-centre,normal);
                toEnd=across>3. ? 100. : abs(dot(p.xy-float2(-2628.47,-4062.71),tangent))+1.1;
            }
        }
    }
    float2 q=float2(dot(p.xy,tangent),dot(p.xy,float2(-tangent.y,tangent.x)));
    float side=abs(dot(p.xy,float2(-route.y,route.x))-route.z);
    float verge=(district || road)?abs(side-route.w):20.;
    float fade=1.-smoothstep(.047,.23,fp);
    float w=clamp(fp*.59,.0023,.084);
    // At a grazing angle the camera footprint is much longer than it is
    // wide. Filter fine relief along its long axis and the atlas by area.
    float reach=fp*max(1.,.51/max(nv,.048));
    float lod=log2(max(.79,sqrt(fp*reach)*118.));
    float4 g=atlas.sample(grain,p.xy*.1167,level(lod));
    float4 longWave=atlas.sample(grain,float2(p.x*.044+p.y*.025,p.y*.044-p.x*.025),level(lod-1.2));
    float wear=g.x-.46;
    float damp=smoothstep(.52,.726,longWave.y+.213*(g.w-.5)+.109*wear);
    float3 a;
    float glass=.008;
    if (surface>=5u && surface<=7u) {
        // Compacted stone, worn earth, or grass. The two lighter trails
        // follow the actual centre of the path rather than the world grid.
        float2 centre=.5*(face.a.xy+face.c.xy);
        float across=dot(p.xy-centre,float2(-tangent.y,tangent.x));
        float trail=1.-smoothstep(.051,.29,abs(abs(across+.21*wear)-.289));
        float mixin=smoothstep(.24,.76,longWave.y+.24*wear);
        float3 base=surface==5u ? mix(float3(.329,.261,.174),float3(.473,.397,.296),mixin) :
                    surface==6u ? mix(float3(.169,.098,.044),float3(.344,.266,.18),mixin) :
                                  mix(float3(.067,.116,.028),float3(.162,.205,.049),mixin);
        float grit=(.874+.727*wear+.32*(g.w-.5)+.081*trail);
        float stones=smoothstep(.674,.84,g.x+.152*g.y)*(1.-smoothstep(.019,.064,reach));
        a=base*(grit-.26*damp)+float3(.182,.159,.14)*stones*(surface==5u?1.:.21);
        glass=.002+.018*damp;
    } else if(m==104) {
        float gates=smoothstep(2.9,5.1,toEnd);
        float kerb=(1.-smoothstep(.04,.67,verge))*(.27+.73*gates);
        // Use the packed lane count where available. An estimated width
        // elsewhere only affects wear, never the paint or traffic direction.
        float laneCount=style==0u ? clamp(round(route.w*.61),1.,4.) :
                    style==5u ? 2. : float(style%5u);
        float laneWidth=max(2.4,2.*route.w/laneCount);
        float across=side+route.w+.155*(longWave.y-.5)+.071*(g.y-.5);
        float tracks=abs(abs(fract(across/laneWidth)-.5)*laneWidth-.768);
        float polish=(district || road) ? (1.-smoothstep(.073,.51,tracks))*gates : 0.;
        float grit=.867+.57*wear+.34*(g.w-.5)+.31*(longWave.y-.45);
        float edge=kerb*(.31+.29*(g.y-.5));
        float cracks=.53*g.z*(1.-smoothstep(.029,.12,reach));
        float tone=grit*(1.-(.129+.114*(g.y-.5))*polish-edge-cracks);
        a=float3(.112,.111,.113)*max(.24,tone);
        float stone=(smoothstep(.691,.921,g.x)-.054)*(1.-smoothstep(.008,.032,reach));
        a+=float3(.032,.031,.029)*stone+float3(.018,.011,.005)*g.y*kerb;
        glass=.009+damp*(.061+.105*l.dusk)+.009*kerb*fade;
        if((district || (core && !keyed)) && reach<.51)
            streetRepair(a,glass,p.xy,reach,g,district,route,face,courses);
        if (id==60979u && abs(face.a.z-.272)<.00001)
            a=mix(a,float3(.025,.179,.287)*(.87+.28*g.x),.83);
        if(district && style!=0u && fp<.56) {
            float divider = abs(fract((side+route.w)/laneWidth+.5)-.5)*laneWidth;
            float dash = smoothstep(.05,.19,fract(q.x/6.)*6.)*(1.-smoothstep(2.03,2.16,fract(q.x/6.)*6.));
            float line = (1.-smoothstep(.038,.061+w,divider))*dash*step(.67,verge)*step(1.5,laneCount);
            float margin = min(abs(verge-.19),abs(verge-.389));
            float restriction = style==5u ? 0. : 1.-smoothstep(.029,.052+w,margin);
            // The paired approaches at the southern fork of the
            // Stockwell bend share a stop in the kerb restrictions.
            if(style>=6u && abs(p.x+2621.34)<8.) {
                float reachFork=length(p.xy-float2(-2621.34,-4076.01));
                restriction*=smoothstep(6.91,7.24,reachFork);
            }
            float intact=.96-.39*smoothstep(.58,.74,g.x+.19*wear)-.173*g.z;
            float3 pigment=style>=6u ? float3(.479,.037,.028):float3(.867,.598,.103);
            float alpha=gates*intact*(1.-smoothstep(.079,.39,fp));
            a=mix(a,float3(.758,.732,.661),line*alpha);
            a=mix(a,pigment,restriction*alpha);
        }
        if(district && style!=0u && verge<.56 && reach<.136) {
            // Offset opposing gullies. Two banks of slots leave a central
            // rib, with mean iron tone retained as individual bars recede.
            float x=fract((q.x+step(route.z,q.y)*8.17)/23.6)-.5;
            float2 grate=abs(float2(x*23.6,verge-.248));
            float b=clamp(reach*.58,.003,.079);
            float sd=max(grate.x-.279,grate.y-.192);
            float iron=(1.-smoothstep(-b,b,sd))*gates*(1.-smoothstep(.067,.136,reach));
            float strip=max(grate.x-.244,abs(grate.y-.083)-.061);
            float bars=abs(fract(grate.x/.061)-.5);
            float slots=mix(.54,1.-smoothstep(.18,.361,bars),1.-smoothstep(.012,.037,reach));
            float dark=slots*(1.-smoothstep(-b,b,strip));
            float rim=1.-smoothstep(.004-b,.013+b,abs(sd+.017));
            float cast=.74+.63*rim*min(1.,.013/b)+.23*wear-.61*dark;
            a=mix(a,float3(.081,.075,.068)*cast,iron);
            glass*=1.-.74*iron;
        }
    } else if(m==105 || m==106) {
        // Staggered Yorkstone and granite, with a light arris on one edge of the bed joint.
        float2 size=m==105?float2(.912,.602):float2(.91,.281);
        // The outer pack lays a single granite strip on top of each flagged
        // footway. Measure inward from the outside edge of its actual ribbon,
        // keeping two or three full rows of flags right up to the kerb.
        bool flags=keyed && m==105 && abs(face.a.z-.121)<.0001;
        bool granite=keyed && m==106 && abs(face.a.z-.134)<.0001;
        if(flags || granite) {
            float2 n=float2(-tangent.y,tangent.x);
            float2 diagonal=face.c.xy-face.a.xy;
            float2 centre=.5*(face.a.xy+face.c.xy);
            float across=dot(p.xy-centre,n);
            float edge=abs(dot(diagonal,n))*.5-abs(across);
            q.y=flags ? edge : .14;
            if(flags) size.y=.585;
            q.x+=step(0.,across)*.314;
        }
        // Larger slabs on pavements, smaller interlocking blocks under
        // wheels, and individual dark granite setts on surviving mews.
        bool yard=surface==2u && face.a.z>.138;
        if(yard) size=float2(.22,.11);
        if(surface==3u) size=float2(.228,.156);
        if(surface==4u) size=float2(2.734,1.716);
        if(surface==8u) size=float2(2.9,.154);
        float2 uv=q/size;
        uv.x+=.5*fmod(abs(floor(uv.y)),2.);
        float2 r=fract(uv);
        float2 delta=min(r,1.-r)*size;
        float seam=min(delta.x,delta.y);
        float pick=hash(floor(uv),15u);
        float small=1.-smoothstep(.017,.067,reach);
        float bed=1.-smoothstep(.002,.006+w,seam);
        float lip=(1.-smoothstep(.004,.017+w,min(r.x*size.x,r.y*size.y)))*(1.-bed);
        float shadow=(.58*bed-.24*lip)*min(1.,.012/w);
        float flake=.154*(1.-smoothstep(.002,.027,seam))*smoothstep(.64,.76,g.x);
        a=(m==105?float3(.345,.326,.291):float3(.362,.364,.347));
        if(yard) a=float3(.256,.237,.211)*(.832+.28*pick);
        if(surface==3u) a=mix(float3(.117,.119,.124),float3(.346,.316,.267),pick);
        if(surface==4u) a=float3(.318,.302,.278);
        if(surface==8u) {
            float tree=noise(float2(q.x*.989,q.y*38.41)+.74*pick);
            a=float3(.214,.133,.077)*(.867+.23*tree);
        }
        a*=(.886+.202*pick+.274*(g.w-.5)+.331*wear)*(1.-fade*(shadow+flake));
        // Ochre variation follows whole flags. Darker fines settle against
        // the joints. Keep the granite cooler and reveal its individual chips.
        float tint=pick-.5;
        float dirt=1.-smoothstep(.003,.061,seam);
        float chips=smoothstep(.741,.936,g.x)*small;
        a*=1.-.118*damp-.158*dirt*fade*(.28+g.y);
        a*=m==105 ? float3(1.+.081*tint,1.,1.-.153*tint) : float3(1.+.241*chips);
        glass=.009+(.038+.067*l.dusk)*damp*(1.-bed);
        if (yard || surface==3u) {
            // Filter the courses as a unit once individual stones would alias.
            float blend=smoothstep(.041,.178,reach);
            float3 average=yard?float3(.206,.19,.171):float3(.184,.173,.161);
            a=mix(a,average*(.949+.26*wear-.092*damp),blend);
        }
        // Flush utility covers, including the inset rim, two key slots
        // and the alternating chequers of the iron casting. One per slab at most.
        // Hand-set footways (including the Fulham returns) have their
        // own fittings. Keep the generated covers on mapped strips.
        if(m==105 && surface==0u && (road || flags) && pick<.041 && reach<.085) {
            float2 box=(r-.5)*size;
            float2 edge=abs(box)-float2(.268,.174);
            float sdf=max(edge.x,edge.y);
            float rim=1.-smoothstep(-w,.003+w,abs(sdf+.014)-.006);
            float2 hatch=fract(float2(box.x+box.y,box.x-box.y)*19.)-.5;
            float studs=(1.-smoothstep(.16,.29,length(hatch)))*(1.-smoothstep(.008,.027,reach));
            float2 lock=abs(box)-float2(.201,0.);
            float slot=1.-smoothstep(-w,w,max(abs(lock.x)-.017,lock.y-.009));
            float iron=.67+.28*wear+.34*studs+.61*rim-.51*slot;
            float mask=(1.-smoothstep(-w,w,sdf))*(1.-smoothstep(.041,.085,reach));
            // Some high-street trays retain an inset piece of the same stone.
            float inset=step(.027,pick)*(1.-smoothstep(-.038-w,-.033+w,sdf))*(1.-slot);
            a=mix(a,mix(float3(.111,.103,.091)*iron,a*.905,inset),mask);
            glass=mix(glass,.058+.076*damp,mask*(1.-inset));
        }
    } else {
        // Road paint has a chipped edge and worn glass beads, not solid colour.
        float broken=smoothstep(.48,.731,1.-g.x+.19*(g.w-.5));
        float pigment=.967-.47*broken*fade-.14*g.z;
        a=mix(float3(.112,.112,.113),m==107?float3(.762,.737,.671):float3(.84,.533,.046),pigment);
        glass=.008+.04*damp;
    }
    return Finish{a,a*(.053*l.dusk),glass,.47};
}
