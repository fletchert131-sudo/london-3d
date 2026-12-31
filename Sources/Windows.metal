inline float slot(float x, float centre, float halfWidth, float fp) {
    return 1. - smoothstep(halfWidth - max(.001, fp * .5), halfWidth + max(.001, fp * .5), abs(x - centre));
}
inline float3 practicalWhite(float t) {
    float3 tungsten = float3(1., .496, .204), neutral = float3(1., .887, .719), cold = float3(.488, .781, 1.);
    return mix(mix(tungsten, neutral, smoothstep(.12, .61, t)), cold, smoothstep(.61, .96, t));
}
struct Suite {
    float3 daylight, radiance;
    float blinds;
};
inline Suite rooms(float2 uv, float2 slope, float2 panel, float fp, uint id, bool office, bool ground,
                   thread const Day &l) {
    float seed = rand(id + 191);
    float storey = floor(uv.y);
    float cells = ground ? 3. : office ? floor(3. + 4. * seed) : 2.;
    float2 roomCell = float2(floor((uv.x + floor(seed * 7.)) / cells), storey);
    float rnd = hash(roomCell, id);
    float suite = hash(float2(roomCell.x, floor(storey * .5)), id + 71);
    float tenant = hash(float2(floor((storey + 1.) / 3.), 81.), id);
    float floorRand = hash(float2(storey, 62.), id);
    float desk = hash(uv, id + 112);
    float fill = ground ? .73 : office ? .41 : .333;
    float usage = .40 * rnd + .27 * suite + .22 * floorRand + .11 * tenant;
    float power = .421 + .098 * seed;
    if (office)
        usage = .34 * rnd + .22 * suite + .29 * floorRand + .15 * tenant;
    float active =
        smoothstep(power + .175 - fill * .235 - .049, power + .175 - fill * .235 + .033, usage - .017 * l.night);
    if (ground)
        active = .12 + .88 * smoothstep(.19, .49, rnd);
    if (office && !ground && floorRand < .137)
        active *= .048;
    float tint = office ? .065 + .272 * tenant + .714 * seed + .11 * (suite - .5) : .072 + .28 * suite;
    if (ground)
        tint = .19 + .44 * tenant + .29 * (rnd - .5);
    float3 spectrum = practicalWhite(tint);
    float jitter = hash(roomCell, id + 581);
    float watt = exp2((jitter - .73) * 4.62);
    float intensity = (.009 + .594 * active) * watt * (.82 + .32 * desk);
    if (ground)
        intensity = (.24 + .53 * active) * (.108 + .26 * jitter);
    float blindStep = hash(float2(floor(uv.x / 2.), storey), id + 491);
    float lowered = step(.64, blindStep) * (.25 + .74 * desk);
    float blinds = smoothstep(1. - lowered - .015, 1. - lowered + .014, fract(uv.y)) * step(.01, lowered);
    float daylight = .038 + .064 * desk;
    float ceilingBand = slot(fract(uv.y), .785, .062, clamp(fp / panel.y, .016, .71));
    float fold = hash(uv, id + 1111);
    float received = (.207 + .133 * desk + .681 * ceilingBand) * mix(.38, 1.27, smoothstep(.14, .83, fold));

    float detail = 1. - smoothstep(.43, 1.36, fp);
    if (detail > .001) {
        float2 box = float2(cells, 1.) * panel;
        float2 pos = fract(float2((uv.x + floor(seed * 7.)) / cells, uv.y)) * box;
        float2 reach = select(pos, box - pos, slope > 0.) / max(abs(slope), float2(.00001));
        float depth = office ? 7.32 : 4.3;
        float t = min(min(reach.x, reach.y), depth);
        float2 hit = pos + slope * t;
        float3 q = float3(hit / box, t);
        float ceiling = step(reach.y, min(depth, reach.x)) * step(0., slope.y);
        float floorHit = step(reach.y, min(depth, reach.x)) * step(slope.y, 0.);
        float side = step(reach.x, min(depth, reach.y));
        float along = mix(hit.x, q.z, side);
        float post = gridLine(along * .435, .024, fp * .22);
        float wainscot = smoothstep(.22, .27, q.y);
        float downlight = gridLine(hit.x * .49, .071, fp * .31) * gridLine(q.z * .5, .318, fp * .27);
        float strip = gridLine(q.z * .47, .034, fp * .31) * (1. - gridLine(hit.x * .22, .056, fp * .12));
        float light = mix(downlight, strip, step(.49, tenant));
        float stripAbove = slot(q.y, .869, .028, fp * .21) * (.35 + .65 * gridLine(along * .31, .36, fp * .23));
        float wall = (.095 + .47 * wainscot) * (.85 + .15 * suite) * (1. - .58 * post) + stripAbove * .88;
        float shadow = 1. - .38 * exp(-.81 * t);
        float lamp = ceiling * (.73 + light * 3.8);
        float room = mix(wall, .094 + .038 * post, floorHit);
        room = mix(room, lamp, ceiling) * shadow;
        float2 furniture = pos + slope * (1.03 + 1.36 * rnd);
        float unit = fract(furniture.x * .575);
        float top = furniture.y / box.y;
        float counter = slot(top, .234, .02, fp * .32);
        float monitor = slot(top, .348, .064, fp * .22) * slot(unit, .5, .154, fp * .5);
        float stool = slot(top, .191, .094, fp * .21) * slot(unit, .562, .096, fp * .37);
        float screens = max(counter, max(monitor, stool));
        float column = gridLine(furniture.x / 4.36, .026, fp * .112);
        float mask = 1. - .83 * max(screens, column) * smoothstep(.91, 1.50, t);
        if (!office) {
            float curtains = smoothstep(.32, .38, abs(fract(uv.x) - .5)) * (.51 + .41 * desk);
            mask *= 1. - curtains * .82;
            room += .85 * slot(q.y, .54, .076, fp * .20) * slot(fract(along * .27), .54, .105, fp * .135);
        }
        if (ground) {
            float shelving = gridLine(top * 7., .055, fp * .86) * (1. - smoothstep(.42, .72, top));
            mask *= .56 + .44 * smoothstep(.19, .27, top);
            room +=
                shelving * .15 + gridLine(unit * 3., .19, fp * 1.04) * .123 * (1. - smoothstep(.34, .72, top));
        }
        room *= mask;
        room += .35 * ceilingBand * (1. - lowered);
        float screen = gridLine(fract(uv.y) * 23., .082, fp * 3.);
        float slats = blinds * (1. - .19 * screen);
        received = mix(received, mix(room, .224 + .07 * desk, slats), detail);
        daylight = mix(daylight, .014 + .18 * min(room, .81) + .105 * slats, detail);
    }
    received *= 1. - .344 * blinds;
    if (office && !ground) {
        float work = step(.443, tenant) * step(.531, floorRand);
        received += .254 * ceilingBand * work;
    }
    Suite ret;
    ret.daylight = float3(.84, .902, .94) * daylight;
    ret.radiance = spectrum * (received * intensity + .0009);
    ret.blinds = blinds;
    return ret;
}
inline Finish frontage(float3 p, float3 n, float3 d, int m, uint id, float x, float fp, thread const Day &l, Face face) {
    Finish a = {float3(.22), float3(0), 0., .18};
    float seed = rand(id), shift = rand(id + 226);
    bool brick = m == 30 || (m == 33 && seed > .67);
    bool classic = brick || m == 31 || m == 32;
    bool horizontal = (m == 34 && seed < .57) || (m == 33 && shift < .45);
    bool base = p.z < 4.6;
    float height = base ? 4.6 : classic ? 3.09 + shift * .71 : 3.42 + shift * .62;
    float width = base ? 2.85 + .68 * seed : classic ? 2.19 + 1.24 * seed : 1.49 + seed * .91;
    float2 axis = float2(-n.y, n.x);
    // Both triangles of shell() begin with the two ends of the same
    // ground edge in plan and end at eaves height. Reconstruct the whole
    // frontage so a return never cuts a sash in half. This table excludes
    // custom shop meshes, individually coded houses and the historic core.
    uint code = uint(face.c.w) & 255u;
    uint location = uint(face.c.w) >> 8;
    bool entry = false;
    bool blank = false;
    float courseX=x;
    float origin=0.;
    bool fitted = code >= 128u;
    uint use = (code >> 4) & 7u;
    bool homes = fitted && (use==1u || use==6u);
    bool service = fitted && use==3u;
    bool shop = fitted && use==4u;
    float datum = 4.6;
    float span = 0.;
    float right = 0.;
    float bays = 1.;
    float margin = 0.;
    if (fitted) {
        float2 edge = face.b.xy-face.a.xy;
        span = max(.001,length(edge));
        axis = edge/span;
        x = clamp(dot(p.xy-face.a.xy,axis),0.,span-.0001);
        right = span-x;
        courseX=x;
        float top = face.c.z;
        float rise = homes ? 3.01 : use==5u ? 3.62 : classic ? 3.24 : 3.66;
        float effective = max(2.1,top-.186);
        float levels = float(code & 15u);
        if (levels==0.)
            levels = max(1.,floor((effective-(homes?.22:.58))/rise+.5));
        float pitch = effective/levels;
        datum = levels<1.5 ? effective :
                clamp(pitch+(homes?.176:shop?.783:.48),pitch,min(pitch*1.22,effective-(levels-1.)*2.32));
        base = p.z < datum || levels<1.5;
        height = base ? datum : (effective-datum)/(levels-1.);
        margin = min(.123*span,classic?.317:.188);
        float bayWidth = base && !homes ? (use==5u ? 2.57 : 3.09+.56*shift)
                       : classic ? 2.11+.83*seed : 1.71+.59*seed;
        float run=span;
        if (base && location!=0u) {
            // An off-centre opening separates two independent runs of bays.
            // Keep brick bonds, parapets and upper floors continuous.
            float pos=clamp(span*float(location-1u)/126.,.847,span-.847);
            float halfDoor=min(homes?.873:1.16,min(pos,span-pos));
            if (abs(x-pos)<=halfDoor) {
                entry=true;
                run=2.*halfDoor;
                x-=pos-halfDoor;
                origin=24.;
                margin=0.;
            } else {
                if (x>pos) {
                    x-=pos+halfDoor;
                    run=span-pos-halfDoor;
                    origin=48.;
                } else {
                    run=pos-halfDoor;
                }
                blank=run<1.23;
                margin=min(margin,.123*run);
            }
        }
        bays = entry ? 1. : max(1.,rint((run-2.*margin)/bayWidth));
        width = max(.16,(run-2.*margin)/bays);
        x = clamp(x-margin,.0,width*bays-.0001);
    }
    float2 cell = float2(origin+x/width, base ? p.z/datum : 1.+(p.z-datum)/height);
    float2 f = fract(cell), df = fp / float2(width, height);
    float2 along = float2(dot(d.xy, axis), d.z);
    float2 slope = along / max(.146, abs(dot(d, n)));
    float2 inset = slope * (base ? .24 : classic ? .221 : .116) / float2(width, height);
    float2 g = f + inset;
    float3 wall;
    if (brick)
        wall = mix(float3(.105, .064, .053), float3(.391, .179, .095), shift);
    else if (m == 31 || m == 32)
        wall = mix(float3(.34, .298, .242), float3(.68, .627, .515), shift);
    else if (m == 33)
        wall = float3(.254, .225, .202);
    else if (m == 34)
        wall = mix(float3(.156, .164, .174), float3(.593, .58, .545), shift);
    else
        wall = mix(float3(.079, .073, .067), float3(.143, .147, .151), shift);
    float3 metal = mix(float3(.041, .045, .049), float3(.316, .326, .338), smoothstep(.43, .89, shift));
    float broad = gridLine(cell.x * .3333, .045, df.x * .213);
    float side = classic ? .158 + .08 * shift : .053 + .056 * shift;
    if (horizontal)
        side = .019;
    float bottom = classic ? .196 : .109;
    float top = classic ? .815 : .865;
    if (base) {
        side = classic ? .137 : .061;
        bottom = .061;
        top = classic ? .773 : .891;
    }
    if (fitted) {
        if (base && (homes || (use==0u && classic && face.c.z<15.75)) && !entry) {
            side=classic?.211:.132;
            bottom=.213;
            top=.787;
        }
        if (entry) {
            side=clamp(.5-(homes?.656:.916)/width,.093,.344);
            bottom=.037;
            top=min(.902,2.91/height);
        }
        if (service) {
            side=.097;
            bottom=base?.033:.427;
            top=base?min(.873,4.07/height):.769;
        }
        if (blank || span<1.66 || height<2.19 || p.z>face.c.z-.18)
            side=.499;
    }
    float foot = slot(f.y, bottom - .014, .022, df.y);
    float lintel = slot(f.y, top + .037, .043, df.y);
    float2 halfSpan = float2(.5 - side, (top - bottom) * .5);
    float2 centre = float2(.5, (top + bottom) * .5);
    float2 region = 1. - smoothstep(halfSpan - .5 * df - .0001, halfSpan + .5 * df + .0001, abs(f - centre));
    float2 back = 1. - smoothstep(halfSpan - .5 * df - .0001, halfSpan + .5 * df + .0001, abs(g - centre));
    float opening = region.x * region.y;
    float paneArea = mix(back.x * back.y, 1., smoothstep(.61, 1.95, fp)) * opening;
    if (!classic && !base && !horizontal)
        paneArea *= 1. - .91 * broad;
    float seam = gridLine(cell.y, .016, df.y * .64);
    float groove = gridLine(cell.x, .029, df.x * .47);
    float piers = 1. - .53 * groove;
    float lintelShadow = slot(f.y, top - .015, .081, df.y);
    float recess = 1. - .62 * (opening - paneArea) - .23 * lintelShadow;
    float3 sill = classic ? float3(.46, .421, .37) : metal;
    if (fp < .52) {
        float2 block = float2(courseX, p.z) * (brick ? float2(4.57, 13.333) : float2(.843, 1.62));
        block.x += .5 * floor(block.y);
        float joint = max(gridLine(block.x, .026, fp * (brick ? 2.18 : .51)),
                          gridLine(block.y, .049, fp * (brick ? 6.66 : .81)));
        float granular = hash(block, id);
        float mottled = layers(float2(courseX * .62, p.z * .114));
        float runoff = noise(float2(courseX * 2.43, p.z * .11));
        float3 aged = wall * (.825 + .263 * mottled + .071 * runoff + (.5 - granular) * (brick ? .33 : .109));
        aged = mix(aged, brick ? float3(.269, .213, .179) : wall * .538, joint * .63);
        wall = mix(wall, aged, 1. - smoothstep(.17, .52, fp));
    }
    float course = gridLine(cell.y - .924, .025, df.y * .55);
    wall = mix(wall, sill, foot * region.x * .935);
    wall *= recess * (1. - .39 * seam - .19 * course) * piers;
    wall += lintel * region.x * (classic ? .062 : .019);
    if (base && (!fitted || (shop && !entry))) {
        float fascia = slot(f.y, .826, .064, df.y);
        wall = mix(wall, mix(float3(.018, .044, .047), float3(.107, .067, .055), shift), fascia * region.x);
    }
    float post = gridLine(g.x - .5, .018, df.x * .52);
    float rail = gridLine(g.y - (classic ? .531 : .685), .013, df.y * .53);
    if (base && !homes && !(fitted && use==0u && classic && !entry && face.c.z<15.75)) {
        post = gridLine(g.x * 3., .022, df.x * 1.4);
        rail = gridLine(g.y - .616, .015, df.y * .5);
    }
    float bar = classic ? max(post * step(.27, seed), rail) : max(post * .84, rail * step(.71, seed));
    if (fp<.57 && classic) {
        // Recessed timber sash stops, glazing bars and short stone stools.
        float close = 1.-smoothstep(.068,.57,fp);
        float2 reach = abs(g-centre)/halfSpan;
        float stops = smoothstep(.85,.975,max(reach.x,reach.y));
        float astragal = max(gridLine((g.x-.5)/halfSpan.x*1.5+.5,.021,df.x*3.),
                             gridLine((g.y-centre.y)/halfSpan.y*2.,.023,df.y*3.));
        if (!base) bar = max(bar,close*max(stops,.718*astragal));
        float span = 1.-smoothstep(halfSpan.x+.041,halfSpan.x+.075,abs(f.x-.5));
        wall = mix(wall,sill*1.18,close*span*slot(f.y,bottom-.019,.022,df.y));
        wall *= 1.-.27*close*span*slot(f.y,bottom-.055,.018,df.y);
        if (!base || (fitted && !shop && !service && !entry)) {
            // Small masonry buildings. A splayed lintel above the opening,
            // shallow keystone, drip edge, lower staining and inner sash shadow.
            float h = (f.y-top)*height;
            float depth = smoothstep(.0,.294,h);
            float dx = abs(f.x-.5) * width;
            float field = 1.-smoothstep(.0,.043,dx-halfSpan.x*width-.156*depth);
            float voussoir = gridLine((f.x-.5)*width*4.77/(1.+.213*depth)+.5,.053,fp*2.45);
            float crown = field * slot(h,.139,.124,fp) * close;
            float key = (1.-smoothstep(.095,.147,dx)) * slot(h,.192,.171,fp)*close;
            wall=mix(wall, mix(sill,wall,.504)*(.987-.387*voussoir),crown);
            wall=mix(wall,sill*1.19,key*(brick?.48:.84));
            float streak = (.596+.404*noise(float2(x*13.72,p.z*.69)))
                * slot(dx,halfSpan.x*width-.02,.031,fp)*slot(f.y,bottom-.111,.079,df.y);
            wall *= 1.-.264*streak*close;
        }
        if (base && (!fitted || (shop && !entry))) {
            float3 fascia=mix(float3(.019,.068,.061),float3(.095,.035,.023),seed);
            float mask=slot(f.y,.884,.084,df.y)*span;
            wall=mix(wall,fascia,mask*close);
            wall+=.26*float3(.99,.794,.46)*slot(f.y,.807,.006,df.y)*close*span;
        }
    }
    float glass = paneArea * (1. - bar * .91);
    Suite room = rooms(cell + inset, slope, float2(width, height), fp, id, !brick, base, l);
    float3 pane = mix(float3(.013, .020, .027), float3(.04, .077, .093), seed);
    pane += room.daylight * (brick ? .68 : .45) * (1. - .81 * l.dusk);
    float3 casing = classic && seed > .62 ? float3(.48, .472, .44) : metal * .58;
    if (base && classic && fp<.31 && !homes && !service && (!fitted || shop || entry)) {
        float close = 1.-smoothstep(.087,.31,fp);
        float transom = slot(g.y,.685,.011,df.y);
        float fanlight = gridLine(g.x*6.,.039,df.x*3.)*step(.686,g.y);
        float panels = slot(g.y,.118,.063,df.y);
        float frame = close*max(transom,max(fanlight,panels));
        bar=max(bar,frame);
        glass*=1.-frame;
        casing=mix(casing,mix(float3(.026,.099,.078),float3(.147,.042,.032),seed),frame);
    }
    a.albedo = mix(mix(wall, casing, bar * paneArea), pane, glass);
    a.glass = glass * (brick ? .138 : base ? .298 : .26);
    a.emission = room.radiance * glass * mix(base ? .114 : .018, 1., l.dusk);
    if (base && top > .81)
        a.emission += slot(f.y, .881, .006, df.y) * region.x * float3(.62, .41, .226) * l.dusk;
    if (fitted) {
        float z=p.z, distance=min(courseX,right);
        float3 pale=float3(.447,.409,.339);
        float3 coat=seed<.23?float3(.022,.059,.044):seed<.52?float3(.031,.058,.086):
                    seed<.78?float3(.123,.048,.034):float3(.043,.038,.033);
        if (service && base) {
            // Utilitarian plots keep their broad wall and recessed doors.
            float shutter=slot(f.x,.5,.388,df.x)*slot(f.y,.5*(top+bottom),.5*(top-bottom),df.y);
            if (span<2.64 || height<2.2) shutter=0.;
            float lip=gridLine(z*11.,.074,5.5*fp);
            float3 enamel=mix(float3(.086,.11,.12),float3(.287,.264,.237),shift);
            a.albedo=mix(wall*1.14,enamel*(.83-.29*lip+.15*noise(p.xy*2.)),shutter);
            a.emission=0.;
            a.glass=.023;
        }
        if (fp<.38) {
            float near=1.-smoothstep(.073,.38,fp);
            float u=(g.x-.5)*width;
            float v=g.y*height;
            float dx=abs(u);
            // Raised panels on residential doors. Public and office doors
            // have paired leaves, a mid rail and brass pulls at hand height.
            if (entry) {
                float wood=slot(v,1.09,.988,fp);
                float inset=slot(dx,.266,.193,fp)*slot(fract(v*.997),.5,.39,fp);
                float rim=inset-slot(dx,.266,.166,fp)*slot(fract(v*.997),.5,.342,fp);
                float pull=slot(dx,homes?.438:.093,.022,fp)*slot(v,1.13,.176,fp);
                float stiles=max(slot(dx,.0,.039,fp),slot(v,.87,.037,fp));
                float lock=slot(v,1.035,.044,fp)*slot(dx,.392,.03,fp);
                float brass=homes?max(lock,slot(v,.985,.027,fp)*slot(dx,0.,.164,fp)):pull;
                float mask=paneArea*near*max(brass,homes?wood:stiles);
                float3 joinery=coat*(1.05+.41*rim-.34*inset);
                a.albedo=mix(a.albedo,mix(joinery,float3(.632,.381,.093),brass),mask);
                a.glass*=1.-.762*mask;
                a.emission*=1.-mask;
                float frame=width*(.5-side);
                float casingEdge=slot(abs((f.x-.5)*width),frame+.052,.042,fp);
                float barEdge=slot(f.y,top+.01,.017,df.y)*slot(f.x,.5,.5-side+.093,df.x);
                float trim=near*max(barEdge,casingEdge*step(f.y,top+.032));
                a.albedo=mix(a.albedo,homes?pale:coat,trim);
                a.glass*=1.-trim;
                a.emission*=1.-trim;
            }
            if (shop && base && !entry) {
                float panel=slot(g.y,.081,.069,df.y);
                float fascia=slot(f.y,.836,.068,df.y);
                float edge=slot(f.y,.915,.014,df.y)+slot(f.y,.756,.014,df.y);
                float trim=saturate(panel+fascia+.612*edge)*near;
                a.albedo=mix(a.albedo,coat*(1.+.92*edge),trim);
                a.glass*=1.-trim;
                a.emission*=1.-trim;
                float wash=slot(g.y,.714,.012,df.y)*paneArea;
                a.emission+=float3(.614,.368,.205)*wash*near*l.dusk;
            }
            float cap=slot(z,face.c.z-.137,.086,fp);
            float band=slot(z,datum+.033,.089,fp);
            float reveal=slot(z,face.c.z-.254,.033,fp)+slot(z,datum-.114,.04,fp);
            float baseLine=slot(z,.211,.157,fp)*(entry?0.:1.);
            float trim=saturate(cap+band*(classic?.75:.41)+baseLine*.59)*near;
            a.albedo=mix(a.albedo,classic?pale:metal*.93,trim);
            a.albedo*=1.-near*(.311*reveal+.14*baseLine+.127*(1.-smoothstep(.027,.21,distance)));
            a.glass*=1.-trim;
            a.emission*=1.-trim;
        }
    }
    return a;
}
inline Finish axe(float3 p, float3 n, float3 d, int m, uint id, float fp, thread const Day &l) {
    Finish a = {float3(.2), float3(0.), 0., .114};
    float2 loc = p.xy - float2(289.5, 503.5);
    float radius = max(1., length(loc));
    float az = atan2(loc.y, loc.x) * (36. / PI) + 36.;
    float2 tangent = normalize(float2(-loc.y, loc.x));
    float2 slope = float2(dot(d.xy, tangent), d.z) / max(.176, abs(dot(n, d)));
    if (m == 70) {
        a.albedo = float3(.68, .697, .716);
        a.glass = .14;
        a.emission = l.dusk * float3(.035, .046, .057) * (.44 + .52 * smoothstep(12., 140., p.z)) +
                     l.dusk * float3(.314, .191, .073) * exp(-p.z * .207);
        return a;
    }
    if (m == 71) {
        a.albedo = float3(.073, .096, .12);
        a.glass = .204;
        return a;
    }
    if (m == 72) {
        a.albedo = float3(.057, .081, .099);
        a.glass = .667;
        return a;
    }
    if (m == 73) {
        float2 uv = float2(az, p.z / 8.38);
        float frame = max(gridLine(az, .028, fp * .35), gridLine(p.z / 3.73, .017, fp * .16));
        Suite room = rooms(uv, slope, float2(1.94, 8.38), fp, 202, true, true, l);
        a.glass = .32 * (1. - .78 * frame);
        a.albedo = mix(float3(.019, .041, .045) + room.daylight * .44, float3(.21, .24, .25), frame);
        a.emission = room.radiance * (.28 + 2. * l.dusk) * (1. - frame);
        return a;
    }
    float level = (p.z - 8.4) / 4.08;
    bool dome = p.z > 155.279;
    if (dome) {
        float u = asin(clamp((p.z - 70.) / 110., 0., 1.));
        level = 36. + 7. * saturate((u - .8866) / .638);
    }
    float ax = az - level;
    float bx = az + level;
    float fw = fp * (11.46 / radius + .245) * .51;
    float thin = max(gridLine(ax, .029, fw), gridLine(bx, .028, fw));
    float rib = max(gridLine(bx * .25, .008, fw * .25), gridLine(ax * .25, .012, fw * .25));
    float transom = gridLine(level, .018, .134 * fp);
    float twill = max(thin, .74 * transom);
    float2 tile = floor(float2(ax, bx));
    float rough = hash(tile, 202);
    float spiral = 1. - smoothstep(1.82 - fw * .68, 2.02 + fw * .68, abs(fract((ax + 4.) / 12.) * 12. - 6.));
    spiral *= 1. - smoothstep(153., 162., p.z);
    float spandrel = gridLine(level - .078, .087, .121 * fp);
    float bracing = max(rib, .41 * gridLine(ax * .25 - .034, .013, fw * .25));
    float2 roomUV = float2(az, level);
    Suite room = rooms(roomUV, slope, float2(radius * .08727, 4.08), fp, 202, true, false, l);
    float3 tint = mix(float3(.019, .047, .064), float3(.052, .103, .117), rough);
    float3 pane = mix(tint + room.daylight * .38, float3(.007, .018, .03), .91 * spiral);
    pane *= 1. - .44 * spandrel;
    float3 frame = mix(float3(.056, .077, .084), float3(.4, .463, .487), bracing);
    a.albedo = mix(pane, frame, max(twill, bracing));
    a.glass = (.389 + .042 * rough - .173 * spiral) * (1. - .66 * twill) * (1. - .30 * spandrel);
    float3 emit = room.radiance * (.026 + 1.17 * l.dusk) * (1. - .85 * spandrel);
    if (l.dusk > .5 && !dome) {
        float lamp = gridLine(level - .759, .041, fp * .14);
        float suite = hash(float2(floor(az * .193), floor(level)), 202);
        float floorLevel = hash(float2(8., floor(level)), 203);
        float band = .015 + .017 * suite + .224 * smoothstep(.378, .805, .61 * floorLevel + .39 * suite);
        float3 white = mix(float3(.537, .769, 1.), float3(.985, .851, .667), smoothstep(.48, .98, suite));
        emit += white * band * (.42 + 1.66 * lamp + .293 * rough) * (1. - spandrel * .87);
    }
    if (dome) {
        a.glass = .365 + .044 * rough;
        float restaurant = .069 + .473 * gridLine(p.z / 5.1, .046, fp * .125) + .109 * rough;
        emit = l.dusk * float3(1., .636, .28) * restaurant * smoothstep(154., 163., p.z) *
               (1. - smoothstep(171., 179., p.z));
        a.albedo *= .61;
    }
    a.emission =
        emit * (1. - max(twill, bracing)) * (1. - .966 * spiral) + bracing * float3(.014, .021, .029) * l.dusk;
    return a;
}

// One Angel Court. A strip spans either one flat bay or 1/12 of a curved return.
// Use the same surface coordinate for reflected rays and for the direct view.
inline float3 courtStrip(Face face, float2 bary) {
    uint key = uint(face.b.w);
    float t = face.a.z == face.b.z ? bary.x + bary.y : bary.x;
    float turn = float(key >> 10) * .002;
    float u = float((key >> 4) & 63u) + (turn > 0. ? (float(key & 15u) + t) / 12. : t);
    return float3(u, turn * (t - .5), turn);
}

inline Finish court(float3 p, float3 n, float3 d, int m, float3 strip, float fp, thread const Day &l) {
    Finish a = {float3(.2), float3(0), 0., .15};
    float u = strip.x;
    float x = dot(p.xy, float2(-n.y, n.x));
    float level = p.z < 5.6 ? p.z / 5.6 : p.z < 28.7 ? 1. + (p.z - 5.6) / 3.85 : 7. + (p.z - 28.7) / 3.76;
    float2 uv = float2(u, level);
    float2 slope = float2(dot(d.xy, float2(-n.y, n.x)), d.z) / max(.16, abs(dot(d, n)));
    if (m == 99) {
        float2 rock = float2(x, p.z) + p.yx * .23;
        float variation = layers(rock * 5.7) + .36 * noise(rock * 56.);
        float joint = gridLine(x * .74, .012, fp * .38);
        a.albedo = float3(.168, .169, .185) * (.41 + .92 * variation) * (1. - .58 * joint);
        return a;
    }
    if (m == 102) {
        float blade = noise(p.xy * 19.) * .24 + noise(p.xy * 2.4) * .14;
        float stripe = .075 * cos(p.x * 2.4);
        blade += .32 * (layers(p.xy * 1.01) - .54) + .13 * (hash(p.xy * 72., 901) - .5);
        a.albedo = float3(.087, .144, .046) * (.58 + blade + stripe);
        return a;
    }
    if (m == 100) {
        float2 leaf = p.xy + p.z * float2(.7, 1.1);
        float tuft = layers(leaf * 13.) + .24 * (noise(leaf * 41.) - .5) + .13 * n.z;
        a.albedo = mix(float3(.015, .032, .014), float3(.123, .187, .067), tuft * tuft);
        return a;
    }
    if (m == 103) {
        // Satin steel above, a radial aluminium recess for the mat below.
        float2 v = p.xy - float2(-212.16,595.4);
        float s = dot(v, float2(-.15411, .98805));
        float q = dot(v, float2(-.98805,-.15411));
        float r = length(float2(abs(s)-2.26,q-1.56));
        if (p.z < .24) {
            float rim = smoothstep(1.356,1.377,r);
            a.albedo = mix(float3(.017,.021,.026) * (.54 + .61 * gridLine(q*27.,.24,fp*12.)),
                           float3(.319,.326,.346),rim);
            a.glass = .27*rim;
        } else {
            float line = gridLine(p.z*66., .134, fp*29.);
            a.albedo = float3(.116,.137,.148) * (.72 + .38*line);
            a.glass = .29;
            a.emission = float3(1.,.74,.49)*l.dusk*1.35*slot(r,1.19,.019,fp)*step(n.z,-.8);
        }
        return a;
    }
    if (m == 101 && p.z < 3.25) {
        float border = max(slot(p.z,1.06,.012,fp),slot(p.z,1.47,.012,fp));
        a.albedo = mix(float3(.012,.035,.042),float3(.51),border);
        a.glass = .26 - .18*border;
        return a;
    }
    if (m == 101) {
        float bars = gridLine(x / 1.8, .011, fp * .27);
        a.albedo = float3(.076, .116, .136);
        a.glass = .405 - .16 * bars;
        return a;
    }
    if (m == 97) {
        // Pale perforated aluminium over the plant storey, with continuous vertical folds.
        float flute = gridLine(u * 29., .204, fp * 5.);
        float stile = gridLine(u * 2., .019, fp * .33);
        float rim = smoothstep(100.78, 100.9, p.z);
        float body = .68 + .21 * flute + .18 * stile + .16 * rim;
        a.albedo = float3(.311, .329, .365) * body;
        float inner = gridLine(u * 4., .084, fp * .64) * slot(p.z, 98.53, 1.88, fp);
        float dots = gridLine(u * 67., .22, fp * 11.) * gridLine(p.z * 23., .23, fp * 11.);
        a.albedo *= 1. - .24 * inner - .41 * dots + .06 * noise(float2(u * 31., p.z));
        a.glass = .173 + .14 * stile;
        a.emission = float3(.015, .019, .027) * l.dusk * body;
        return a;
    }
    bool base = p.z < 5.6;
    if (m == 98) {
        uv.x = x / 3.4;
        Suite room = rooms(uv, slope, float2(3.4, base ? 5.6 : 3.85), fp, 477, true, base, l);
        float shade = slot(fract(level), .8, .089, fp * .25);
        a.albedo = float3(.031, .054, .066) + .52 * room.daylight;
        a.glass = .367 - .12 * shade;
        a.emission = room.radiance * (.11 + 1.44 * l.dusk) * (1. - shade * .78);
        return a;
    }

    // The opal mask obscures floor slabs, a column behind the bend and one third
    // of each straight module. Keep the backing grid separate from the glass seals.
    bool bent = strip.z > 0.;
    float y = fract(level);
    float2 fw = fp / float2(3., 3.76);
    float side = gridLine(u, .165, fw.x * .46);
    float slab = gridLine(level, .135, fw.y * .5);
    float seal = max(gridLine(level, .0051, fw.y * .52), gridLine(u - .165, .005, fw.x * .5));
    seal = max(seal, gridLine(u + .165, .005, fw.x * .5));
    float rail = slot(y, .814, .012, fw.y);
    float vents = slot(y, .798, .008, fw.y) * (1. - gridLine(u * 2., .041, fw.x));
    float clear = (1. - side) * (1. - slab);
    float pane = hash(uv, 873);
    float edge = gridLine(u, .124, .053 + fw.x * .44);
    float veil = saturate(.79 * side + .19 * edge + .61 * slab + .38 * rail);
    float column = bent ? slot(fract(u), .51 - clamp(slope.x, -.9, .9) * .25, .10, fw.x) : 0.;
    Suite room = rooms(uv, slope, float2(3., base ? 5.6 : 3.76), fp, 873, true, base, l);
    float3 backing = float3(.022, .054, .074) + room.daylight * .43 + .027 * (pane - .5);
    float shade = smoothstep(.45, .62, hash(float2(floor(u*.5), floor(level)), 887));
    backing += shade * room.blinds * float3(.043, .055, .062);
    backing *= 1. - .36 * slot(y, .807, .031, fw.y);
    float3 frit = float3(.165, .244, .297) * (.84 + .13 * pane + .036 * noise(p.xy * 5.));
    float micro = gridLine(u * 192., .14, fp * 32.) * gridLine(p.z * 64., .14, fp * 32.);
    float3 opal = mix(backing, frit, .032 + .71 * veil + .057 * micro) + column * .13;
    a.albedo = mix(opal * (1. - .46 * vents), float3(.04, .057, .067), seal);
    a.glass = (.493 - veil * .147 + .089 * (pane - .5)) * (1. - .86 * seal);
    // Broad skylight on the printed ceramic pattern, even when the face is in shade.
    a.emission = (1. - l.dusk) * float3(.012, .017, .021) * (veil + .28 * edge) * (1. - seal);
    float suite = hash(float2(floor(u * .217), floor(level)), 875);
    float row = hash(float2(82., floor(level)), 876);
    float occupancy = smoothstep(.27, .74, .55 * row + .45 * suite);
    float band = slot(y, .78, .023, fw.y);
    float3 lamps = mix(float3(.73, .854, 1.), float3(1., .784, .556), suite);
    float3 fill = lamps * (.009 + .109 * occupancy) * (.49 + .55 * pane + 1.3 * band) * (1. - .56 * room.blinds);
    a.emission += (room.radiance * (.06 + 1.18 * l.dusk) + l.dusk * fill) * clear *
                 (1. - .91 * seal) * (1. - .86 * column);
    return a;
}

// The faceted double skin of 22 Bishopsgate and the black reveals of No. 8.
// The floor module also drives the steelwork in Tools/bishopsgate.py.
inline Finish bishopsgate(float3 p, float3 n, float3 d, uint id, float x, float fp, thread const Day &l) {
    Finish a = {float3(.1),float3(0.),0.,.086};
    bool eight = id==62490;
    bool lobby = p.z < 8.38;
    float2 scale = float2(eight ? 1.48 : 1.505, eight ? 3.815 : 4.04);
    float2 uv = float2(x,p.z-.3)/scale;
    float2 du = fp/scale, f = fract(uv);
    float2 slope = float2(dot(d.xy,float2(-n.y,n.x)),d.z)/max(.21,abs(dot(n,d)));
    float2 inner = uv + slope * (eight ? .143 : .372) / scale;
    float2 cell = floor(inner);
    float room = hash(float2(floor(cell.x/5.),cell.y),id);
    float level = hash(float2(7.,cell.y),id+121);
    float blind = smoothstep(.47,.93,hash(float2(floor(cell.x/2.),cell.y),id+94));
    float cover = smoothstep(.971-.58*blind-du.y,.985-.58*blind+du.y,fract(inner.y));
    float variation = hash(floor(uv),id);
    float transom = gridLine(uv.y,.018,.53*du.y);
    float mullion = gridLine(inner.x,.036,.55*du.x);
    float belt = slot(f.y,eight?.121:.093,eight?.112:.087,du.y);
    float frame = max(transom,mullion);
    float3 glass = eight ? float3(.053,.091,.111) : float3(.041,.088,.122);
    glass *= .912+.19*variation;
    float3 trim = eight ? float3(.095,.118,.143) : float3(.279,.353,.408);
    float3 lining = eight ? float3(.016,.022,.027) : float3(.076,.122,.158);
    Suite suite = rooms(inner,slope,scale,fp,id,true,lobby,l);
    float3 roomLight = suite.daylight*(.183+.247*room)*(1.-l.dusk);
    float3 blindTint = float3(.206,.261,.291)*(.801+.247*room);
    float slats = gridLine(inner.y*41.,.178,du.y*22.);
    float3 pane = mix(glass+roomLight,blindTint*(1.-.19*slats),.743*cover);
    a.albedo = mix(mix(pane,lining,belt),trim,frame);
    a.glass = (eight?.386:.516) * (1.-.72*frame) * (1.-.39*belt) * (.94+.08*variation);
    float ceiling = slot(fract(inner.y),.771,.034,du.y);
    float3 office = mix(float3(.731,.875,1.),float3(1.,.806,.576),level);
    float occupied = smoothstep(.34,.73,.42*level+.58*room);
    float3 lit = suite.radiance*(.34+.39*occupied) + office*occupied*(.042+.31*ceiling);
    a.emission = (1.-frame)*(1.-.934*belt)*(1.-.67*cover)*lit*l.dusk;
    // The crown is screened mechanical plant with a separate viewing floor.
    if (!eight && p.z>259.) {
        float fin = gridLine(uv.x*.25,.017,.172*du.x);
        float line = gridLine(p.z*3.8,.17,fp*2.);
        a.albedo = mix(glass*(.79+.32*line),trim,max(fin,mullion*.42));
        a.glass = .341*(1.-.63*fin);
        a.emission *= .043;
    } else if (!eight && p.z>251. && p.z<255.) {
        a.emission += l.dusk*float3(.248,.186,.111)*(.223+.79*room)*(1.-frame)*(1.-belt);
    }
    return a;
}

// The two-storey cottages of Lothrop, Marne and Kilravock Streets.
// Use the midpoint of the whole wall so both triangles make one choice.
// The closely spaced parallel terraces follow the diagonal of Harrow Road.
inline bool queensParkRow(float2 centre, float2 tangent, float w, float levels, bool front) {
    float2 local = centre - float2(-8732.,2223.);
    return front && levels==2. && w>=3.8 && w<5.8 && local.x > -179. && local.x < 182.
        && abs(local.y+.161*local.x)<68. && abs(tangent.y+.161*tangent.x)<.14;
}

// The main room has a pair of margin-light sashes, the bedrooms have single
// sashes. All three use the same interior model as the other homes. The
// patterned brick heads, stone cills, pot guards and door hoods are relief.
__attribute__((noinline)) Finish queensParkCottage(
    float x, float z, float w, float h, float2 tangent, float3 n, float3 d,
    float fp, float row, uint code, uint seed, thread const Day &l) {
    bool ground = z<h;
    bool left = x<w*.5;
    bool door = ground && left==((code&1u)==0u);
    float y = ground ? z : z-h;
    float dx = x-w*(left?.25:.75);
    float ax = abs(dx);
    float pick = rand(seed+61u);
    float clay = rand(seed+43u);
    float detail = 1.-smoothstep(.046,.29,fp);
    float fine = 1.-smoothstep(.013,.083,fp);
    float3 chalk = float3(.786,.724,.612)*(.89+.14*pick);
    float3 joinery = float3(.835,.806,.733)*(.89+.12*clay);
    float3 fired = float3(.328,.083,.039);
    float3 stock = mix(float3(.154,.084,.052),float3(.304,.168,.088),.25+.62*clay);
    float hw = door ? .519 : min(.407*w*.5,ground?.876:.471);
    float sill = door ? .24 : h*(ground?.224:.195);
    float head = h*(ground?.789:.748);
    float spring = head-hw;
    float arc = length(float2(dx,max(0.,y-spring)))-hw;
    float jamb = door ? arc : ax-hw;
    float edge = max(jamb,max(sill-y,y-head));
    float opening = 1.-smoothstep(-.5*fp,.5*fp+.0001,edge);
    float3 wall = stock;
    if (detail>.001) {
        float course = floor(z/.076);
        float2 unit = float2(x/.225+.5*fmod(course,2.),z/.076);
        float joints = max(gridLine(unit.x,.024,fp*2.4),gridLine(unit.y,.058,fp*6.8));
        float run = hash(unit,seed);
        float patina = noise(float2(x*.88,z*.42));
        // Courses of red dressings pass behind the cream lintels.
        float bond = slot(y,head-.06,.077,fp);
        float band = slot(y,sill-.038,.04,fp)*(door?0.:1.);
        float3 brick = mix(stock,fired,.78*max(bond,band));
        brick *= (.867+.22*patina)*(1.+(run-.5)*.43*fine);
        brick = mix(brick,float3(.384,.339,.255),.49*joints*fine);
        brick *= 1.-.34*(1.-smoothstep(.14,.71,z));
        float tooth = gridLine(x/.26,.24,fp*1.93);
        brick *= 1.-slot(y,h-.24,.083,fp)*(.32+.17*tooth);
        float3 dressed = mix(chalk,chalk*.78,slot(y,head+.053,.016,fp));
        float hood, shadow;
        if (door) {
            float pier = slot(ax,hw+.061,.065,fp)*slot(y,.5*(spring+sill),.5*(spring-sill),fp);
            float capital = slot(ax,hw+.08,.12,fp)*slot(y,spring,.074,fp);
            float arch = slot(arc,.065,.072,fp)*smoothstep(spring-.029,spring+.029,y);
            float upper = y-head;
            // Alternate a hood with coloured voussoirs and a gabled hood
            // with a small stone badge. Adjacent doors share the same order.
            bool gable = row < -30. || (row>0. && row<23.);
            float rise = upper+.63*ax;
            float span = slot(dx,0.,.758,fp);
            float ring = slot(arc,.194,.067,fp)*smoothstep(spring-.05,spring+.05,y);
            brick = mix(brick,fired*(1.-.35*gridLine(ax*6.7,.045,fp*3.4)*fine),ring);
            float badge = slot(length(float2(dx,upper-.146)),.067,.029,fp);
            float cap = gable ? max(slot(rise,.342,.063,fp)*span,badge*fine)
                               : slot(arc,.274,.025,fp)*smoothstep(spring-.05,spring+.05,y);
            hood = max(max(arch,cap),max(pier,capital));
            shadow = max(slot(arc,-.035,.038,fp),gable ? slot(rise,.24,.051,fp)*span : 0.);
        } else {
            float span = slot(dx,0.,hw+.133,fp);
            float corbel = slot(ax,hw-.027,.061,fp)*slot(y,sill-.187,.097,fp);
            float lintel = slot(y,head+.089,.092,fp)*span;
            float cornice = slot(y,head+.186,.029,fp)*slot(dx,0.,hw+.165,fp);
            float cill = slot(y,sill-.055,.06,fp)*span;
            hood = max(max(cill,corbel),max(lintel,cornice));
            shadow = max(slot(y,sill-.146,.062,fp)*span,slot(ax,hw+.039,.042,fp)*slot(y,head-.025,.19,fp));
        }
        brick *= 1.-.36*shadow;
        brick = mix(brick,dressed,hood);
        brick *= 1.-.38*slot(edge,.009,.014,fp)*fine;
        float pipe = x-.086;
        float strap = gridLine(z/1.48,.017,fp*.43);
        brick *= 1.-.38*slot(pipe,.069,.049,fp);
        float metal = .024+.032*strap+.073*slot(pipe,-.017,.009,fp);
        brick = mix(brick,float3(metal),slot(pipe,0.,.041+.02*strap,fp));
        wall = mix(wall,brick,detail);
    }
    Finish f = {wall,float3(0.),0.,.35};
    if (opening<.001) return f;
    float2 slope = float2(dot(d.xy,tangent),d.z)/max(.14,abs(dot(n,d)));
    float recess = door ? .231 : .143;
    float2 q = float2(dx,y)+slope*recess;
    float u = abs(q.x);
    float side = door ? length(float2(q.x,max(0.,q.y-spring)))-hw : u-hw;
    float frame = max(side,max(sill-q.y,q.y-head));
    float inside = 1.-smoothstep(-.5*fp,.5*fp+.0001,frame);
    float bead = smoothstep(-.064-.5*fp,-.064+.5*fp+.0001,frame);
    float3 panel;
    float glass;
    if (door) {
        float3 paint = pick < .19 ? float3(.164,.024,.016) : pick < .38 ? float3(.016,.057,.073)
                     : pick < .64 ? float3(.022,.079,.046) : pick < .85 ? float3(.018,.019,.022)
                     : float3(.219,.267,.248);
        float mid = .5*(sill+spring);
        float groove = max(abs(u-.211)-.154,abs(abs(q.y-mid)-.444)-.346);
        float bevel = slot(groove,0.,.026,fp);
        float chevron = gridLine((q.y+.84*u)/.107,.044,4.6*fp)*step(q.y,mid)*step(groove,0.);
        paint *= 1.+fine*(.39*slot(groove,.031,.012,fp)-.41*bevel-.35*chevron);
        float face = slot(q.x,0.,.142,fp)*slot(q.y,mid,.041,fp);
        float handle = slot(length(float2(q.x,q.y-mid-.426)),.046,.015,fp);
        float brass = slot(q.x,0.,.125,fp)*slot(q.y,mid+.011,.008,fp);
        paint = mix(paint,float3(.016,.016,.015),max(face,handle)*detail)+brass*fine*float3(.51,.302,.086);
        float fan = smoothstep(spring-.012,spring+.018,q.y);
        float spoke = max(slot(q.x,0.,.013,fp),slot(u,q.y-spring,.013,fp));
        float lights = slot(u,.21,.125,fp)*slot(q.y,mid+.448,.31,fp);
        glass = max(lights,fan*(1.-spoke))*(1.-max(bead,slot(q.y,spring,.041,fp)));
        panel = mix(paint,joinery,max(bead,fan));
        panel = mix(panel,float3(.033,.047,.046),glass);
        // Hall lights have an independent switch, temperature and shade.
        // A closed inner blind can darken the door panes but leave the fanlight lit.
        float hall = rand(seed+251u);
        float bulb = rand(seed+261u);
        float3 glow = mix(float3(1.,.51,.239),float3(.878,.792,.646),bulb);
        float lit = smoothstep(.48+.12*l.night,.65+.12*l.night,hall);
        float blind = mix(.21,1.,smoothstep(.19,.51,rand(seed+269u)));
        float power = .003+.194*lit*(.33+.67*clay)*mix(blind,1.,fan);
        f.emission = glow*power*l.dusk;
    } else {
        float centre = .5*(head+sill);
        float meeting = slot(q.y,centre,.037,fp);
        float post = ground ? slot(q.x,0.,.069,fp) : 0.;
        float margin = slot(u,hw-.173,.011,fp);
        if (ground) margin = max(margin,slot(u,.171,.011,fp));
        margin = max(margin,slot(abs(q.y-centre),.5*(head-sill)-.175,.011,fp));
        float bars = max(max(meeting,bead),max(post,margin*detail));
        glass = 1.-bars;
        float2 panelSize = float2(.5*w,h);
        float2 cell = (float2(x,z)+slope*recess)/panelSize;
        Suite room = rooms(cell,slope,panelSize,fp,seed,false,false,l);
        float fabric = hash(float2(left?0.:1.,ground?0.:1.),seed+75u);
        float drawn = smoothstep(hw*(.23+.54*pick),hw*.87,u)*step(.41,fabric);
        float pleat = .91+.09*cos(71.*q.x)*fine;
        float3 pane = float3(.021,.033,.041)+.56*room.daylight*(1.-.86*l.dusk);
        pane += float3(.226,.203,.172)*drawn*pleat*(1.-.82*l.dusk);
        f.emission = room.radiance*mix(.014,.82,l.dusk)*(1.-.67*drawn);
        panel = mix(pane,joinery,bars);
    }
    float shade = mix(.47,.95,smoothstep(0.,.259,head-q.y));
    float3 recessed = mix(wall*.25,panel*shade,inside);
    float guard = 0.;
    if (!door && pick>.22 && fine>.001) {
        float curl = slot(length(float2(ax-hw+.114,y-sill-.085)),.057,.011,fp);
        float iron = slot(y,sill+.148,.012,fp);
        float foot = slot(ax,hw-.056,.013,fp)*slot(y,sill+.073,.082,fp);
        guard = max(max(curl,foot),iron)*fine;
    }
    f.albedo = mix(wall,mix(recessed,float3(.017,.019,.017),guard),opening);
    float clear = opening*inside*glass*(1.-guard);
    f.glass = .188*clear;
    f.emission *= clear;
    return f;
}

// Three comparison streets on the actual centre-line bearings. Restrict
// these finishes to original two-storey, two-bay street fronts. No known
// garden paths, hoods, built bay windows or corner returns are in the set.
inline uint terraceStudy(float2 centre, float2 tangent) {
    bool west = centre.x < -9000.;
    bool south = centre.y < -3700.;
    if ((!west && centre.x < 6300.) || (west && !south && centre.x < -10000.)) return 0u;
    float2 anchor = !west ? float2(6717.735,2475.39) :
                    south ? float2(-10724.81,-4106.73) : float2(-9635.04,2436.115);
    float2 u = !west ? float2(.06630288,.99779954) :
               south ? float2(.37766432,-.92594258) : float2(-.9801871,-.19807384);
    float2 v = float2(u.y,-u.x);
    float2 delta = centre-anchor;
    float reach = !west ? 182.72 : south ? 144.36 : 162.54;
    if (abs(dot(delta,u))>=reach || abs(dot(delta,v))>=16. || abs(dot(tangent,v))>=.17)
        return 0u;
    return !west ? 2u : south ? 3u : 1u;
}

// Holland Park Mews. West to east in both elevations. These datums meet
// the stair landings, balcony returns and projecting stone heads in the mesh.
__attribute__((noinline)) Finish coachHouse(float x, float z, float w, float2 tangent,
    float3 n, float3 d, float fp, bool south, thread const Day &l) {
    float stepWidth = w/(south?34.:33.);
    float plot = floor(x/stepWidth);
    float u = x-(plot+.5)*stepWidth;
    uint seed = uint(plot)+(south?8869u:9239u);
    float wear = rand(seed+45u);
    float colour = rand(seed+129u);
    float detail = 1.-smoothstep(.044,.327,fp);
    float fine = 1.-smoothstep(.014,.091,fp);
    float3 cream = float3(.763,.717,.62)*(.87+.16*wear);
    float3 stock = mix(float3(.209,.139,.083),float3(.352,.264,.156),wear);
    float3 brick = rand(seed+433u)<.173 ? cream*.89 : stock;
    float3 coat = colour<.18 ? float3(.023,.049,.073) : colour<.33 ? float3(.025,.079,.052)
                 : colour<.55 ? float3(.118,.159,.141) : colour<.71 ? float3(.043,.043,.047)
                 : colour<.81 ? float3(.176,.062,.039) : cream*.83;
    bool above = z>=3.198;
    bool garage = !above && u>.77;
    bool door = above ? abs(u)<1.088 : !garage && u>-1.672;
    float axis = above ? (door?0.:(u<0.?-2.197:2.197)) : garage?2.231:door?-.974:-2.407;
    float dx = u-axis;
    float hw = garage ? 1.155 : above ? (door?.556:.593) : door?.478:.431;
    float sill = garage ? .14 : above ? (door?3.198:3.899) : door?.148:2.002;
    float head = garage ? 2.619 : above ? (door?5.606:5.536) : door?2.269:2.883;
    float curvature = above || garage ? 0. : .119;
    float curve = head-curvature*(dx*dx)/(hw*hw);
    float rim = max(abs(dx)-hw,max(sill-z,z-curve));
    if (detail>.001) {
        float course = floor(z/.076);
        float2 bond = float2(u/.224+.5*fmod(course,2.),z/.076);
        float line = max(gridLine(bond.x,.023,fp*2.47),gridLine(bond.y,.053,fp*6.81));
        float ash = hash(bond,seed);
        brick *= (.911+.141*noise(float2(u*.62,z*.384)))*(1.+fine*(ash-.5)*.43);
        brick = mix(brick,float3(.411,.364,.284),line*.573*fine);
        float low = 1.-smoothstep(.171,.68,z);
        brick *= 1.-.32*low;
        if (curvature>0.) {
            float arch = slot(z,curve+.087,.091,fp)*slot(dx,0.,hw+.109,fp);
            float dressed = gridLine(dx*7.1/(1.+max(0.,z-curve)),.028,fp*3.55);
            brick = mix(brick,stock*1.32*(1.-.46*dressed*fine),arch*detail);
        }
        float hood = above && door ? slot(rim,.052,.059,fp) : 0.;
        brick = mix(brick,cream,hood*detail);
        brick *= 1.-.41*slot(rim,.01,.017,fp)*fine;
        brick *= 1.-.32*slot(z,6.296,.102,fp)*detail;
    }
    Finish f = {brick,float3(0.),0.,.46};
    if (rim>=.5*fp+.001) return f;
    float2 slope = float2(dot(d.xy,tangent),d.z)/max(.14,abs(dot(n,d)));
    float inset = garage?.099:door?.178:.152;
    float2 q = float2(dx,z)+inset*slope;
    float aq = abs(q.x);
    float frame = max(aq-hw,max(sill-q.y,q.y-head+curvature*(aq*aq)/(hw*hw)));
    float open = 1.-smoothstep(-fp*.5,fp*.5+.0001,rim);
    float back = 1.-smoothstep(-fp*.5,fp*.5+.0001,frame);
    float bead = smoothstep(-.065-fp*.5,-.065+fp*.5+.0001,frame);
    float glass;
    float3 face;
    if (garage) {
        float panel = .5*hw;
        float centred = (fract(q.x/panel)-.5)*panel;
        float stile = gridLine(q.x/panel,.083,fp*.5/panel);
        float groove = gridLine(q.x*11.72,.059,fp*5.91);
        float rail = max(slot(q.y,.273,.083,fp),slot(q.y,1.981,.067,fp));
        float hinge = slot(abs(centred),panel*.5-.064,.036,fp)*slot(abs(q.y-1.301),.782,.041,fp);
        float latch = slot(aq,.067,.021,fp)*slot(q.y,1.176,.094,fp);
        float arch = slot(q.y,2.263,.18,fp)*slot(centred,0.,.198,fp);
        float paint = .736+.249*max(stile,rail)-.312*groove*fine*(1.-max(stile,rail));
        face = mix(coat*paint,cream*.89,bead);
        face = mix(face,float3(.021,.024,.027),hinge*detail);
        face = mix(face,float3(.611,.378,.134),latch*fine);
        glass = arch*(1.-bead);
        face = mix(face,float3(.029,.051,.057),glass);
        f.emission = float3(.067,.039,.015)*l.dusk*smoothstep(.69,.86,wear);
    } else if (door) {
        float middle = sill+.98;
        float field = max(abs(aq-.203)-.136,abs(abs(q.y-middle)-.407)-.322);
        float panel = 1.-.293*slot(field,0.,.021,fp)*fine+.31*slot(field,.03,.011,fp)*fine;
        float hardware = max(slot(q.x,0.,.128,fp)*slot(q.y,middle,.031,fp),
                             slot(length(float2(q.x+.283,q.y-middle)),0.,.044,fp));
        face = mix(coat*panel,float3(.682,.423,.127),hardware*detail);
        float fan = above ? smoothstep(5.21,5.26,q.y) : 0.;
        float spoke = max(slot(aq,.168,.012,fp),slot(q.x,0.,.013,fp));
        float top = above ? slot(aq,.198,.119,fp)*slot(q.y,4.679,.279,fp) : 0.;
        face = mix(face,cream,max(bead,fan));
        glass = max(fan*(1.-spoke),top)*(1.-bead);
        face = mix(face,float3(.025,.042,.054),glass);
        f.emission = float3(.213,.139,.064)*l.dusk*smoothstep(.476,.705,rand(seed+86u));
    } else {
        float mid = .5*(head+sill);
        float meeting = slot(q.y,mid,.042,fp);
        float bars = max(slot(aq,.178,.011,fp),slot(abs(q.y-mid),.389,.012,fp));
        glass = 1.-max(max(meeting,bead),bars*detail);
        float2 cell = (float2(dx,z-sill)+slope*inset)/float2(2.197,2.713)+float2(axis<0.?1.5:3.5,0.);
        Suite room = rooms(cell,slope,float2(2.197,2.713),fp,seed,false,false,l);
        float curtain = smoothstep(.21,.491,aq)*step(.42,rand(seed+88u));
        float3 pane = float3(.021,.034,.045)+room.daylight*.49*(1.-.78*l.dusk);
        pane += float3(.17,.143,.118)*curtain*(1.-.74*l.dusk);
        f.emission = room.radiance*mix(.016,.76,l.dusk)*(1.-.57*curtain);
        face = mix(cream,pane,glass);
    }
    float shade = mix(.51,.94,smoothstep(0.,.247,head-q.y));
    f.albedo = mix(brick,mix(brick*.249,face*shade,back),open);
    f.glass = (garage?.136:.188)*glass*open*back;
    f.emission *= glass*open*back;
    return f;
}

// Outer residential quads use the same two starting edges on either side
// of their diagonal. The third point is always at the eaves. See homes.py.
__attribute__((noinline)) Finish dwelling(float3 p, float3 n, float3 d, Face face, float fp, thread const Day &l) {
    bool terrace = uint(face.b.w) >= 49804u;
    uint code = uint(face.b.w) - (terrace ? 49604u : 49204u);
    uint style = (code % 200u) / 50u;
    float levels = float((code / 10u) % 5u + 1u);
    float2 edge = face.b.xy - face.a.xy;
    float w = max(.001, length(edge));
    float2 tangent = edge / w;
    float x = clamp(dot(p.xy - face.a.xy, tangent), 0., w-.0005);
    float z = face.c.z;
    float h = z / levels;
    uint seed = uint(hash((face.a.xy + face.b.xy)*.5, code) * 16777215.);
    float tone = rand(code % 200u + 337u);
    bool front = code >= 200u;
    float2 centre = (face.a.xy+face.b.xy)*.5;
    if (terrace && w>253. && w<257.) {
        bool south = uint(face.b.w)==49968u && length(centre-float2(-8460.97,-466.895))<.15;
        bool north = uint(face.b.w)==49870u && length(centre-float2(-8465.915,-458.98))<.15;
        if (south || north)
            return coachHouse(south?w-x:x,p.z,w,south?-tangent:tangent,n,d,fp,south,l);
    }
    if (queensParkRow(centre,tangent,w,levels,front)) {
        float row = centre.y-2223.+.161*(centre.x+8732.);
        return queensParkCottage(x,p.z,w,h,tangent,n,d,fp,row,code,seed,l);
    }
    // The shared roof is a single long wall. Partition only those street
    // faces tagged as a mapped terrace in homes.walls. The same width,
    // starting point and seed are reconstructed by both triangles.
    bool east = false;
    if (terrace) {
        east = centre.x > 6800. && centre.x < 10260. && centre.y > 0. && centre.y < 5560.;
        float span = levels==2. ? (east?5.06:5.18) : levels==3. ? (east?4.96:5.38) : 5.73;
        float homes = max(2.,floor(w/span+.5));
        w /= homes;
        uint plot = min(uint(homes)-1u,uint(floor(x/w)));
        x = clamp(x-float(plot)*w,0.,w-.0005);
        // Pair neighbours around adjoining entrances. Keep a consistent
        // building line and distinguish repairs, paint and occupancy by plot.
        code ^= plot&1u;
        seed = mash(seed+plot*4051u);
        tone = .23*tone+.77*rand(seed+337u);
        if (east && levels==2.) style = uint(rand(seed+23u)<.68);
    }
    // Burrows Road, Holbrook Road, and the long straight reach of Elm
    // Grove Road. The photographed façades include painted brick and exposed
    // stock, single ground bays and two-storey bays with stone dressings.
    uint street = !terrace && front && levels==2. && w>=4.04 && w<6.65
        ? terraceStudy(centre,tangent) : 0u;
    bool fitted = street!=0u;
    if (fitted) {
        float paint = rand(seed+277u);
        style = paint < (street==2u?.14:.34) ? 2u : paint<.72 ? 1u : 0u;
        tone = mix(tone,rand(seed+412u),.71);
    }
    bool classical = style == 3u;
    bool stock = classical || style == 1u;
    bool ground = p.z < h;
    bool render = style == 2u || (classical && ground);
    float bays = max(1., round(w / (classical ? 2.74 : 2.51)));
    if (front && w < 7.05) bays = 2.;
    float pitch = w / bays;
    float col = floor(x / pitch);
    float dz = p.z - h * floor(p.z/h);
    float dx = x - (col + .5) * pitch;
    float variety = rand(seed+43u);
    bool square = !classical && variety < .55;
    bool cottage = !classical && levels<=2. && w>4.14;
    float fall = 1.-smoothstep(.07,.45,fp);
    float fine = 1.-smoothstep(.02,.135,fp);
    float3 lime = float3(.61,.548,.444)*(.96+.08*tone);
    float3 chalk = float3(.78,.743,.656);
    float3 brick = stock ? mix(float3(.228,.17,.11), float3(.394,.302,.181),tone)
                         : mix(float3(.151,.073,.045),float3(.313,.116,.064),tone);
    float3 body = render ? lime*(.89+.12*tone) : brick;
    float3 wall = body;
    float joint = gridLine(p.z/.338,.017,fp*1.74);
    if (fp < .45) {
        float weather = .925 + .137*noise(float2(x*.94,p.z*.37));
        if (!render) {
            float y = p.z / .075;
            float2 block = float2(x/.225 + .5*fmod(floor(y),2.),y);
            float bonds = max(gridLine(block.x,.024,fp*2.5),gridLine(block.y,.057,fp*6.8));
            float clay = hash(block,seed);
            wall *= 1.+fine*(clay-.5)*.424;
            wall = mix(wall, float3(.366,.306,.254), bonds*fine*.63);
        } else {
            wall *= 1.-joint*.26*fine;
        }
        wall *= mix(1.,weather,fall);
        wall *= 1.-(.19+.19*noise(float2(x,1.)))*(1.-smoothstep(.16,.78,p.z));
    }
    float s = abs(dx);
    float sill = max(.43,h*(ground ? .244 : .206));
    float head = min(h-.33,h*(ground ? .818 : .79));
    float hw = min(pitch*.318, ground ? .675+.193*variety : .574+.119*variety);
    if (cottage && ground) hw = min(pitch*.365,1.057);
    bool entranceBay = col == ((code&1u)==0u ? 0. : bays-1.);
    bool entry = front && ground && entranceBay;
    bool bay = !entranceBay && ((terrace && east && levels==2.)
        || (fitted && (ground || street==1u || (street==3u && variety>.67))));
    if (bay) hw = min(pitch*.393,1.041);
    if (entry) {
        hw = min(.585,.349*pitch);
        head = min(h-.146,2.852);
        sill = .24;
    }
    float spring = head - (entry ? (square ? .395 : hw) : 0.);
    float arc = entry ? max(0.,p.z-spring) : 0.;
    float endDist = entry && !square ? length(float2(dx,arc))-hw : s-hw;
    float reveal = max(endDist,max(sill-dz,dz-head));
    float open = 1.-smoothstep(-.51*fp,.51*fp+.0001,reveal);
    bool blind = w < 1.635;
    if (blind) open = 0.;
    float3 timber = tone>.935 && !classical ? float3(.099,.092,.078) : chalk;
    if (!blind && fp < .68) {
        float span = slot(dx,0.,hw+.155,fp);
        float stool = slot(dz,sill-.059,.063,fp)*span;
        float shadow = slot(dz,sill-.163,.053,fp)*span;
        wall *= 1.-shadow*.32*fall;
        float surround = 1.-smoothstep(.113-.5*fp,.113+.5*fp+.0001,reveal);
        float raised = (entry || (classical && !ground && p.z<2.*h)) ? surround : 0.;
        float gauged = slot(dz,head+.093,.094,fp)*slot(dx,0.,hw+.058+.45*(dz-head),fp);
        float joints = gridLine(dx*6.15/(1.+1.13*max(0.,dz-head)),.027,3.*fp);
        float3 voussoir = mix(stock ? brick*.856 : lime, lime, render ? 1. : .08)*(1.-.31*fine*joints);
        wall = mix(wall,voussoir,entry ? 0. : gauged*fall);
        wall = mix(wall,lime*1.08,max(raised,stool)*fall);
        if (entry && square) {
            float hood = slot(dx,0.,hw+.274,fp);
            wall *= 1.-hood*slot(dz,head+.082,.052,fp)*.53*fall;
            wall = mix(wall,lime*1.15,hood*slot(dz,head+.181,.067,fp)*fall);
        }
        if (classical && !ground && p.z < 2.*h) {
            float cap = slot(dz,head+.172,.063,fp)*slot(dx,0.,hw+.26,fp);
            wall *= 1.-slot(dz,head+.082,.047,fp)*span*.34;
            wall = mix(wall,chalk,cap*fall);
        }
        if (fitted && entry && !square) {
            float arch = slot(endDist,.151,.065,fp)*smoothstep(spring-.093,spring+.03,dz);
            float boss = slot(dx,0.,.078,fp)*slot(dz,head+.111,.134,fp);
            float pier = slot(s,hw+.072,.113,fp)*slot(dz,spring,.083,fp);
            float3 stone = mix(lime*.81,chalk,slot(endDist,.182,.018,fp));
            wall = mix(wall,stone,max(max(arch,pier),boss)*fall);
        }
        if ((terrace || fitted) && !entry && (bay || classical || (!render && (ground || fitted)))) {
            // A cast surround and brackets, with the cornice returning
            // over the wider paired sash. Match the top shadow to the opening.
            float lintel = span*slot(dz,head+.087,.088,fp);
            float shelf = slot(dx,0.,hw+.177,fp)*slot(dz,head+.192,.037,fp);
            float corbel = slot(s,hw-.038,.059,fp)*slot(dz,sill-.176,.082,fp);
            wall = mix(wall,chalk,max(max(lintel,shelf),corbel)*fall);
            wall *= 1.-.29*slot(dz,head+.135,.017,fp)*span*fine;
            if (bay) {
                if (fitted && ground) {
                    float plate = slot(dz,sill*.5,.292*sill,fp)*span;
                    float relief = slot(max(abs(s-.447*hw)-.293*hw,abs(dz-sill*.5)-.173*sill),0.,.023,fp);
                    wall = mix(wall,chalk*(.79-.32*relief*fine),plate*fall);
                }
                float cheek = slot(s,hw+.044,.044,fp)*slot(dz,.5*(sill+head),.5*(head-sill),fp);
                float rail = slot(dz,sill-.182,.064,fp)*span;
                wall = mix(wall,chalk*.93,max(cheek,rail)*fall);
                wall *= 1.-.33*span*slot(dz,sill-.293,.045,fp)*fall;
            }
        }
        wall *= 1.-slot(reveal,.012,.019,fp)*.36*fall;
    }
    float lip = z-p.z;
    wall *= 1.-slot(lip,.208,.07,fp)*.41;
    wall = mix(wall,render || classical ? lime : brick*.87,slot(lip,.079,.076,fp));
    if (classical)
        wall = mix(wall,lime*1.06,slot(p.z,h+.011,.098,fp));
    if (front && fp<.29 && w>2.) {
        float pipe = x-.106;
        float collar = gridLine(p.z/1.482,.013,fp*.57);
        wall *= 1.-.33*slot(pipe,.055,.062,fp)*fall;
        float metal = .027 + .092*slot(pipe,-.018,.011,fp)+.04*collar;
        wall = mix(wall,float3(metal,metal*1.11,metal*1.065),slot(pipe,0.,.044+.025*collar,fp)*fall);
    }
    Finish ret = {wall, float3(0), 0., .25};
    if (open < .001) return ret;
    float2 slope = float2(dot(d.xy,tangent),d.z)/max(.135,abs(dot(d,n)));
    // Keep the existing mesh. A shallow central pane and two deeper
    // side lights give the wider assembly different parallax at the edges.
    float paneDepth = entry ? .23 : .148;
    if (bay) paneDepth=.052+.128*smoothstep(.52*hw,.99*hw,s);
    float2 q = float2(dx,dz)+slope*paneDepth;
    float top = entry ? spring : head;
    float depth = entry && !square ? length(float2(q.x,max(0.,q.y-spring)))-hw : abs(q.x)-hw;
    float border = max(depth,max(sill-q.y,q.y-head));
    float back = 1.-smoothstep(-fp*.51,fp*.51+.0001,border);
    float frame = smoothstep(-.076-fp*.5,-.076+fp*.5+.0001,border);
    float shade = mix(.43, .93, smoothstep(0.,.258,head-q.y));
    float3 recess = mix(wall*.29,float3(.062,.048,.038),.67);
    float3 inner;
    float glass;
    if (entry) {
        float3 paint = tone<.34 ? float3(.018,.063,.055) : tone<.65 ? float3(.129,.023,.017)
                             : tone<.85 ? float3(.016,.039,.071) : float3(.023,.025,.026);
        float u = abs(q.x);
        float mid = (sill+top)*.5;
        float inset = max(abs(u-.224)-.155, abs(abs(q.y-mid)-.458)-.36);
        float bevel = slot(inset,0.,.029,fp);
        paint *= 1.-.31*bevel+.31*slot(inset,.036,.013,fp);
        float brass = max(slot(q.x,0.,.149,fp)*slot(q.y,mid,.035,fp),
                          slot(length(float2(q.x+.331,q.y-mid)),0.,.047,fp));
        paint = mix(paint,float3(.843,.513,.166),brass*fine);
        float spokes = max(slot(q.x,0.,.012,fp),slot(u-(q.y-spring),0.,.017,fp));
        if (square) spokes = slot(u,.238,.018,fp);
        float fan = smoothstep(spring+.004,spring+.064,q.y);
        if (square && variety>.24) {
            float light = slot(u,.222,.137,fp)*slot(q.y,mid+.477,.294,fp);
            paint = mix(paint,float3(.059,.087,.096),light);
        }
        glass = fan*(1.-spokes)*(1.-frame);
        inner = mix(paint, timber, max(frame,max(fan,slot(q.y,spring,.044,fp))));
        inner = mix(inner,float3(.04,.052,.057),glass);
        ret.emission = float3(1.,.535,.241)*(.21+.55*tone)*l.dusk;
        if (fitted) {
            float handle = slot(length(float2(q.x,q.y-mid-.396)),.049,.018,fp);
            float escutcheon = slot(q.x,0.,.162,fp)*slot(q.y,mid,.062,fp);
            inner *= 1.-.34*max(escutcheon,handle)*fine;
            inner += max(handle,slot(q.x,0.,.116,fp)*slot(q.y,mid+.009,.013,fp))
                *float3(.52,.271,.088)*fine;
        }
        if (terrace || fitted) {
            float active = smoothstep(.47+.11*l.night,.69+.11*l.night,rand(seed+251u));
            ret.emission = mix(float3(1.,.51,.24),float3(.82,.76,.65),rand(seed+261u))
                         *(.003+.181*active*(.31+.68*tone))*l.dusk;
        }
    } else {
        float centre = (head+sill)*.5;
        float meeting = slot(q.y,centre,.039,fp);
        float panes = classical || tone<.39 ? 3. : 2.;
        float muntin = gridLine((q.x/(2.*hw)+.5)*panes,.018,fp*panes/(4.*hw));
        float crossbar = classical || (cottage && variety>.62) ? slot(abs(q.y-centre),(head-sill)*.25,.013,fp) : 0.;
        if (bay) {
            muntin = slot(abs(q.x),hw*.56,.043,fp);
            crossbar = slot(q.y,head-.316,.031,fp);
            meeting = slot(q.y,centre,.029,fp);
        }
        float bars = max(max(meeting,frame),max(muntin,crossbar)*fall);
        glass = 1.-bars;
        float2 cell = (float2(x,p.z)+slope*paneDepth)/float2(pitch,h);
        Suite r = rooms(cell,slope,float2(pitch,h),fp,seed,false,false,l);
        float3 pane = float3(.021,.034,.041) + r.daylight*.55*(1.-.84*l.dusk);
        float curtain = smoothstep(hw*.62,hw*.83,abs(q.x))*step(.45,hash(floor(cell),seed+228u));
        pane += float3(.151,.133,.104)*curtain*(1.-.73*l.dusk)*(.9+.1*sin(q.x*76.)*fine);
        ret.emission = r.radiance*mix(.014,.822,l.dusk)*(1.-.36*curtain);
        if ((terrace || fitted) && fp<.29) {
            float privacy = hash(float2(col,floor(p.z/h)),seed+993u);
            float height = sill+(head-sill)*(.16+.38*rand(seed+283u));
            float fabric = (1.-smoothstep(height-.017-fp,height+.017+fp,q.y))
                         *step(.67,privacy)*fall;
            float folds = .94+.06*cos(q.x*64.)*fine;
            pane = mix(pane,float3(.28,.254,.219)*folds*(1.-.81*l.dusk),.72*fabric);
            ret.emission *= 1.-.52*fabric;
            if (bay) pane *= 1.-.26*smoothstep(hw*.51,hw*.61,abs(q.x))*fall;
            if (fitted && privacy<.28) {
                float slat = gridLine((q.y-sill)/.061,.12,fp*8.2);
                float shutter = slot(q.y,sill+.365,.379,fp)*fall;
                pane = mix(pane,chalk*(.53-.23*slat*fine)*(1.-.79*l.dusk),shutter);
                ret.emission *= 1.-.76*shutter;
            }
        }
        inner = mix(pane,timber, bars);
    }
    ret.albedo = mix(wall,mix(recess,inner*shade,back),open);
    ret.glass = glass*open*back*.188;
    ret.emission *= glass*open*back;
    return ret;
}
