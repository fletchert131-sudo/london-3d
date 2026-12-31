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

// Existing markings and edge geometry retain their colours and positions.
// A single look-up replaces the repeated multiscale road noise on primary hits.
__attribute__((noinline)) Finish streetFinish(float3 p,float fp,int m,uint id, Face face,
        device const CourseField &courses,texture2d<float> atlas,thread const Day &l) {
    constexpr sampler grain(coord::normalized,address::repeat,filter::linear,mip_filter::linear);
    int2 cell=clamp(int2((p.xy+float2(7520.,1872.))*.5),int2(0),int2(4479,1799));
    // Test the face itself. Distance rounding at the other side of town can
    // shift a hit across several layers of paint. Keep the original City intact.
    bool core = (p.x>=-7490. && p.x<=-3570. && p.y>=-1850. && p.y<=1710.) ||
                (p.x>=-4070. && p.x<=-2150. && p.y>=420. && p.y<=1710.) ||
                (p.x>=-3570. && p.x<=-1390. && p.y>=-1660. && p.y<=784.) ||
                (p.x>=-1390. && p.x<=1390. && p.y>=-1435. && p.y<=1445.);
    bool district = !core && m==104 && id>=21000u && id<57000u &&
                    face.a.z>.14555 && face.a.z<.15105;
    uint road=district || (id>=61000u && id<=61360u) ? 0u : courses.nearest[cell.x+cell.y*4480];
    float4 route=courses.axes[road];
    float2 tangent=road?route.xy:float2(1.,0.);
    if(id>=61000u && id<=61360u) {
        float theta=float(id-61000u)*.00872664626;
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
        float2 ends=float2(dot(p.xy-centre,tangent),dot(p.xy-c,tangent));
        toEnd=id>=39000u ? min(abs(ends.x),abs(ends.y)) : 100.;
    }
    float2 q=float2(dot(p.xy,tangent),dot(p.xy,float2(-tangent.y,tangent.x)));
    float side=abs(dot(p.xy,float2(-route.y,route.x))-route.z);
    float verge=(district || road)?abs(side-route.w):20.;
    float fade=1.-smoothstep(.047,.23,fp);
    float w=clamp(fp*.59,.0023,.084);
    float lod=log2(max(.79,fp*118.));
    float4 g=atlas.sample(grain,p.xy*.1167,level(lod));
    float4 longWave=atlas.sample(grain,float2(p.x*.044+p.y*.025,p.y*.044-p.x*.025),level(lod-1.2));
    float wear=g.x-.46;
    float damp=smoothstep(.52,.726,longWave.y+.213*(g.w-.5)+.109*wear);
    float3 a;
    float glass=.008;
    if(m==104) {
        float kerb=1.-smoothstep(.04,.62,verge);
        float tracks=abs(fract((side+.019*(g.y-.5))/1.69)-.5)*1.69;
        float polish=(1.-smoothstep(.09,.42,tracks))*.108;
        float2 block=p.xy*float2(.119,.213)+float2(.61,.39);
        float2 gap=(float2(.31,.262)-abs(fract(block)-.5))*float2(8.403,4.694);
        float joint=min(gap.x,gap.y)+.083*(g.w-.5);
        float repair=step(.69,hash(floor(block),121u));
        float tar=repair*(1.-smoothstep(.014,.022+w,abs(joint)));
        float patch=repair*smoothstep(-w,.013+w,joint);
        float rough=.867+.56*wear+.398*(g.w-.5)+.32*(longWave.y-.45);
        float tone=rough*(1.-polish-.28*kerb-.126*patch-.32*tar*fade-.53*g.z*fade);
        a=float3(.112,.111,.113)*max(.24,tone);
        a+=float3(.014,.009,.004)*g.y*kerb;
        if(district && style!=0u && fp<.56) {
            float gates = smoothstep(2.9,5.1,toEnd);
            float laneCount = style==5u ? 2. : float(style%5u);
            float laneWidth = max(2.4, 2.*route.w/max(1.,laneCount));
            float divider = abs(fract((side+route.w)/laneWidth+.5)-.5)*laneWidth;
            float dash = smoothstep(.05,.19,fract(q.x/6.)*6.)*(1.-smoothstep(2.03,2.16,fract(q.x/6.)*6.));
            float line = (1.-smoothstep(.038,.061+w,divider))*dash*step(.67,verge)*step(1.5,laneCount);
            float margin = min(abs(verge-.19),abs(verge-.389));
            float restriction = style==5u ? 0. : 1.-smoothstep(.029,.052+w,margin);
            float intact=.96-.39*smoothstep(.58,.74,g.x+.19*wear)-.173*g.z;
            float3 pigment=style>=6u ? float3(.479,.037,.028):float3(.867,.598,.103);
            float alpha=gates*intact*(1.-smoothstep(.079,.39,fp));
            a=mix(a,float3(.758,.732,.661),line*alpha);
            a=mix(a,pigment,restriction*alpha);
            float drain=abs(fract(q.x/22.)-.5)*22.;
            float iron=1.-smoothstep(.18,.22+w,max(abs(verge-.23),drain*.8));
            a=mix(a,float3(.028,.025,.022)+.105*step(.54,fract(q.x/.066)),iron*gates*fade);
        }
        glass=.009+damp*(.061+.105*l.dusk)+.009*kerb*fade;
    } else if(m==105 || m==106) {
        // Staggered Yorkstone and granite, with a light arris on one edge of the bed joint.
        float2 size=m==105?float2(.912,.602):float2(.91,.281);
        float2 uv=q/size;
        uv.x+=.5*fmod(abs(floor(uv.y)),2.);
        float2 r=fract(uv);
        float2 delta=min(r,1.-r)*size;
        float seam=min(delta.x,delta.y);
        float pick=hash(floor(uv),15u);
        float bed=1.-smoothstep(.002,.006+w,seam);
        float lip=(1.-smoothstep(.004,.017+w,min(r.x*size.x,r.y*size.y)))*(1.-bed);
        float shadow=(.58*bed-.24*lip)*min(1.,.012/w);
        float flake=.154*(1.-smoothstep(.002,.027,seam))*smoothstep(.64,.76,g.x);
        a=(m==105?float3(.345,.326,.291):float3(.362,.364,.347));
        a*=(.886+.202*pick+.274*(g.w-.5)+.331*wear)*(1.-fade*(shadow+flake));
        a*=1.-.118*damp;
        glass=.009+(.038+.067*l.dusk)*damp*(1.-bed);
        // Flush utility covers, including the inset rim, two key slots
        // and the alternating chequers of the iron casting. One per slab at most.
        if(m==105 && (road || id>=61000u) && pick<.041 && fp<.085) {
            float2 box=(r-.5)*size;
            float2 edge=abs(box)-float2(.268,.174);
            float sdf=max(edge.x,edge.y);
            float rim=1.-smoothstep(-w,.003+w,abs(sdf+.014)-.006);
            float2 hatch=fract(float2(box.x+box.y,box.x-box.y)*19.)-.5;
            float studs=(1.-smoothstep(.16,.29,length(hatch)))*(1.-smoothstep(.011,.033,fp));
            float2 lock=abs(box)-float2(.201,0.);
            float slot=1.-smoothstep(-w,w,max(abs(lock.x)-.017,lock.y-.009));
            float iron=.67+.28*wear+.34*studs+.61*rim-.51*slot;
            float mask=(1.-smoothstep(-w,w,sdf))*(1.-smoothstep(.041,.085,fp));
            a=mix(a,float3(.111,.103,.091)*iron,mask);
            glass=mix(glass,.058+.076*damp,mask);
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
