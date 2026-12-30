// Seeds are shared with distant props. Keep this palette on its own block.
inline bool onPraed(uint id, float3 p) {
    return id>=62310u && id<=62320u && abs(p.x+6250.)<70. && abs(p.y-683.)<70.;
}

// Local coordinates in metres. Origin at the party wall between 155 and 157.
inline float2 praedAxes(float3 p) {
    float2 dp=p.xy-float2(-6250.49,682.6);
    return float2(dot(dp,float2(.6696195,-.7427044)),dot(dp,float2(.7427044,.6696195)));
}
constant float3 shopFinish[] = {
    float3(.023,.021,.019),float3(.55,.295,.127),float3(.204,.074,.028),float3(.843,.716,.54),
    float3(.039,.122,.086),float3(.447,.464,.468),float3(.72,.423,.139),float3(.583,.033,.021),
    float3(.035,.064,.134),float3(.833,.841,.779),float3(.672,.23,.033),float3(.99,.755,.414),
    float3(.509,.155,.056),float3(.529,.638,.442),float3(.119,.042,.027),
    // London stock brick, painted brick, stucco trim, Welsh slate, cast iron, sash, plate glass.
    float3(.503,.396,.253),float3(.779,.741,.656),float3(.804,.754,.673),float3(.117,.129,.148),
    float3(.019,.021,.022),float3(.04,.054,.065),float3(.021,.036,.042),
    float3(.289,.418,.207),float3(.016,.121,.102),float3(.769,.661,.494),float3(.932,.917,.836),
    float3(.017,.235,.18),float3(.515,.276,.119),float3(.759,.614,.419),float3(.24,.079,.05),
    float3(.65,.727,.749),float3(.587,.403,.251),float3(.368,.312,.211),float3(.334,.196,.094),
    float3(.036,.045,.046),float3(.162,.171,.185),float3(.105,.101,.081),float3(.071,.081,.069),
    float3(.868,.831,.756),float3(.472,.059,.037)
};

__attribute__((noinline)) Finish praedFinish(float3 p,float3 n,float3 d,int m,uint id,float fp,thread const Day &l) {
    float2 q=praedAxes(p);
    float3 a=shopFinish[m-200];
    float2 uv=float2(q.y,p.z);
    if(abs(n.z)>.82) uv=q;
    else if(abs(dot(n.xy,float2(.7427,.6696)))>.72) uv.x=q.x;
    float tight=1.-smoothstep(.008,.045,fp);
    float coarse=noise(uv*.851+float(id)*.018);
    float grit=noise(uv*148.);
    float3 light=0.;
    float gloss=.0;
    if(m==215 || m==216) {
        // Stagger the joints. The lower lip catches more sky than the top edge.
        float2 sizes=float2(.223,.076);
        float2 uvb=uv/sizes;
        float odd=fract(floor(uvb.y)*.5);
        uvb.x+=odd;
        float2 cell=floor(uvb);
        float2 xy=fract(uvb);
        float2 margins=min(xy,1.-xy)*sizes;
        float th=min(margins.x,margins.y);
        float cb=hash(cell+float2(12.,55.)), warm=hash(cell+89.);
        float joint=1.-smoothstep(.002,.006+min(.007,fp*.46),th);
        float stain=noise(float2(q.y*3.,p.z*.39)+15.);
        if(m==215) {
            a*=.68+.53*cb;
            a*=mix(float3(.86,.826,.81),float3(1.075,1.022,.953),warm);
            a*=.96+.194*coarse+.18*(grit-.5);
            if(cb<.09)a*=.64;
            a=mix(a,float3(.571,.491,.361)*(.772+.352*grit),joint*.855);
        } else {
            a*=.994+.049*(cb-.5)-.093*joint;
        }
        a*=.902+.18*stain+.131*tight*(noise(uv*69.)-.5);
        a*=1.-tight*(.26*(1.-smoothstep(.0,.09,xy.y))-.17*smoothstep(.89,1.,xy.y));
        float under=min(abs(p.z-7.749),abs(p.z-10.547));
        a*=.99-.278*exp(-7.*under);
        a=mix(m==215?float3(.46,.35,.225):float3(.74,.708,.638),a,1.-smoothstep(.027,.1,fp));
    } else if(m==220) {
        float2 uvw=float2(q.y-.77,p.z-4.85);

        float high=p.z>11.?11.132:p.z>7.8?8.097:4.833;
        float span=p.z>11.?1.493:p.z>7.8?1.872:2.051;
        float u=(p.z-high)/span;
        if(id==62316u || id==62317u) {
            float v=fract((p.z-4.37)/3.13);
            u=p.z<4.?p.z*.26:v;
        }
        float key=hash(float2(floor(uvw.x/2.86),high));
        float slat=step(.36,key)*step(.8-key*.56,u);
        float blind=.77+.123*cos(uvw.y*135.);
        a=mix(float3(.037,.041,.055),float3(.49,.451,.399)*blind,slat);
        a*=.81-.29*smoothstep(.88,1.,u);
        light=(.079+.901*l.dusk)*float3(1.,.59,.282)*step(.48,key)*(.26+.144*key+.212*slat);
        gloss=.398-.198*slat;
        if(id>=62316u && p.z<4.) {
            float x=q.y+.546*d.x;
            float lamp=smoothstep(.79,.98,sin(x*3.62))*exp(-17.*abs(p.z-2.34));
            float shelf=step(.246,fract(x*1.541))*step(.677,fract(p.z*2.33))*(1.-smoothstep(1.31,2.67,p.z));
            a=float3(.08,.054,.033)*(.661+.72*shelf);
            light=(float3(.123,.061,.034)*(.732+shelf*.72)+float3(1.,.631,.26)*lamp)*(.563+1.204*l.dusk);
            gloss=.227;
        }
    } else if(m==221) {
        gloss=.187;
    } else if(m==218) {
        float2 uvb=uv/float2(.291,.175);
        uvb.x+=fract(floor(uvb.y)*.5);
        float ridges=smoothstep(.92,1.,fract(uvb.y))+.39*step(.978,fract(uvb.x));
        a*=.69+.4*hash(floor(uvb))-.39*ridges*tight;
        gloss=.092;
    } else if(m==201 || m==202 || m==227 || m==233) {
        a*=.868+.19*noise(uv*float2(134.,3.8))+.07*coarse;
        if(m==233) a*=.85+.13*hash(floor(q*float2(1.,6.)));
        gloss=.049;
    } else {
        a*=.97+.086*coarse+.12*tight*(grit-.5);
        if(m==205||m==206||m==230) gloss=.28;
        if(m==204||m==219||m==222||m==223||m==235) gloss=.076;
        if(m==225) light=a*(.081+.63*l.dusk);
        if(m==211) light=float3(1.,.647,.352)*(1.78+1.29*l.dusk);
        if(m==217||m==216||m==238) a*=.89+.12*saturate(n.z+.47);
        if(m==226) a*=1.+tight*.061*sin(p.z*570.);
    }
    // Glass transmission uses one extra scene intersection. Fit-out depth and
    // positions are fixed in world space, including under swept camera rays.
    if(m!=221 && p.z<3.245 && q.x>.055 && id!=62314u) {
        float u=q.x;
        float spill=exp(-.411*u);
        float pool=pow(saturate(cos(4.2*q.y))*.47+.53,2.);
        float wall=smoothstep(.04,.32,abs(p.z-3.18))*.49+.51;
        float lit=wall*(.42+.58*spill)*(.77+.23*noise(float2(q.y*2.,p.z)));
        float contact=.39+.61*smoothstep(.245,.69,p.z);
        float3 bulb=float3(1.,.719,.424)*(.296+.495*pool)*(.55+.39*saturate(n.z+.47));
        light+=a*(float3(.087,.103,.124)*spill*(1.-l.dusk)+bulb*lit*(.88+.19*l.dusk))*contact;
        a*=.232+.147*spill;
    }
    Finish out={a,light,gloss,.27};
    return out;
}

inline void praedRoad(thread Finish &f,float3 p,int m,float fp,thread const Day &l) {
    float2 q=praedAxes(p);
    float reach=(1.-smoothstep(13.,19.,abs(q.y)))*smoothstep(-14.18,-11.9,q.x)*(1.-smoothstep(.02,.3,q.x));
    if(reach<=0.) return;
    float fade=reach*(1.-smoothstep(.063,.19,fp));
    float flecks=noise(q*float2(143.,171.));
    float small=noise(q*21.6);
    float r=abs(q.x+1.846);
    float2 uv=float2(q.y,q.x);
    if(m==104) {
        float scuff=noise(q*float2(4.5,1.9));
        float track=sin(q.x*3.65+sin(q.y*.56)*.052)*.5+.5;
        float grit=noise(q*227.);
        float2 street=floor(uv*float2(.094,.556)+float2(.253,.26));
        float2 patch=abs(fract(uv*float2(.094,.556)+float2(.253,.26))-.5);
        float band=min((.393-patch.y)*1.793,(.419-patch.x)*10.63)+.073*(small-.5);
        float tar=step(.527,hash(street+26.));
        float mended=tar*smoothstep(-.009,.012,band);
        float seam=tar*(1.-smoothstep(.007,.03,abs(band)));
        float broken=abs(noise(uv*float2(1.363,.73)+.33*small)-.51);
        float crack=(1.-smoothstep(.001,.011,broken))*smoothstep(.5,.86,scuff);
        float apron=1.-smoothstep(.105,.348,r);
        float3 tarmac=float3(.103,.101,.099)*(.696+.36*scuff+.13*track+.2*small+.274*(grit-.51));
        tarmac*=1.-.155*mended-.31*seam-.421*crack-.393*apron;
        tarmac+=float3(.032,.031,.029)*smoothstep(.756,.909,flecks);
        f.albedo=mix(f.albedo,tarmac,fade);
        f.glass=mix(f.glass,.046+.081*track+.022*seam+apron*.102+.041*mended,fade);
    } else if(m==105 || m==106) {
        float2 scale=float2(.886,.547);
        float2 lane=uv/scale;
        lane.x+=.5*floor(lane.y);
        float kerb=1.-smoothstep(.156,.178,r);
        if(kerb>.5) lane=float2(q.y/.918, .5);
        float2 inset=abs(fract(lane)-.5);
        float gap=min((.5-inset.x)*scale.x,(.5-inset.y)*scale.y);
        float cell=hash(floor(lane)+41.);
        float a=.81+.28*cell+.116*(small-.5)+.161*(flecks-.5);
        float trough=1.-smoothstep(.003,.012+fp*.6,gap);
        float curb=1.-smoothstep(.041,.086,r);
        float contact=1.-smoothstep(.0,.294,-q.x);
        float3 stone=mix(float3(.393,.369,.327),float3(.438,.417,.395),kerb)*a;
        stone*=1.-.611*trough-.249*curb-.54*contact;
        if(m==105)f.albedo=mix(f.albedo,stone,fade);
        f.glass=mix(f.glass,.041+.041*cell+.091*trough,fade);
    } else if(m==107||m==108) {
        float wear=smoothstep(.54,.85,small+.463*(flecks-.5));
        f.albedo=mix(f.albedo,float3(.112,.112,.11),.89*wear*fade);
    }
}
