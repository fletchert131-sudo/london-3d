// Design contribution, Claude Opus 5.6
// BT Tower finish: static LED ribbon, parallax restaurant interiors, reflected architectural light.
inline Finish btTower(float3 p, float3 n, float3 d, int m, uint id, float fp, thread const Day &l) {
    Finish a = {float3(.3), float3(0), 0., .5};
    const float twoPi = 6.2831853;
    float2 q = p.xy - float2(-3769.82, 1278.65);
    float R = max(length(q), .01), th = atan2(q.y, q.x), u = th / twoPi + .5;
    float2 rad = q / R;
    float run = length(d.xy), facing = clamp(-dot(n, d), 0., 1.);
    // Footprint stretched by curvature (fx) and by looking up from the street (fz).
    float fx = fp / clamp(-dot(rad, d.xy) / max(run, .05), .15, 1.), fz = fp / max(run, .15);
    // Shared suite layout: two sociable floors, the rest mostly dark.
    bool rest = p.z > 145. && p.z < 166.;
    float zf = p.z - 145., fl = clamp(floor(zf / 3.5), 0., 5.), h = zf - fl * 3.5;
    float bay = min(floor(u * 36.), 35.), grp = floor(fmod(bay + fl * 5., 36.) / 3.);
    float occ = fl == 3. ? .88 : (fl == 4. ? .46 : (fl == 1. ? .45 : .136));
    float suite = step(hash(float2(grp, fl + 3.), 245u), occ) * step(.16, hash(float2(bay, fl + 17.), 245u));
    float level = .55 + .45 * hash(float2(grp + 40., fl), 245u);
    float3 warm = mix(float3(1., .53, .21), float3(1., .71, .41), hash(float2(grp, fl + 80.), 245u));

    if (m == 244) { // Wrap, pixel grid filtered to the sample footprint
        a.albedo = float3(.012, .012, .018); a.glass = .25; a.rough = .32;
        if (p.z > 166.65 && p.z < 170.85 && dot(n.xy, rad) > .5) {
            const float H = 4.2, pitch = .032;
            float v = (p.z - 166.65) / H, fm = max(fx, fz), blur = smoothstep(.25, .7, fm / pitch);
            float2 g = float2(u * 1476., v * 120.);
            // Artwork snaps to emitters up close and becomes continuous at distance.
            float2 uv = mix((floor(g) + .5) / float2(1476., 120.), float2(u, v), blur);
            float t = (uv.x - .5) * twoPi, y = uv.y, e = max(fz, pitch) / H * .7;
            // Two integer-harmonic edges cross to make one seamless twisting ribbon.
            float A = .5 + .30 * sin(3. * t + .4) + .05 * sin(2. * t);
            float B = .5 + .30 * sin(3. * t + 1.5 + .8 * sin(t)) + .05 * sin(2. * t);
            float lo = min(A, B), hi = max(A, B), gap = hi - lo, away = max(lo - y, y - hi);
            float body = 1. - smoothstep(-e, e, away - .012), front = smoothstep(-.04, .04, B - A);
            float s = clamp((y - lo) / max(gap, .02), 0., 1.); s = mix(1. - s, s, front);
            float fil = .5 + .5 * cos(twoPi * 7. * s);
            fil = mix(.4, fil * fil, 1. - smoothstep(.2, .5, 7. * e / max(gap, .02)));
            float3 blue = float3(.045, .22, 1.), violet = float3(.32, .06, 1.), magenta = float3(1., .04, .46);
            float3 silk = mix(mix(violet, magenta, s * s * .7), mix(blue, violet, s), front);
            silk *= (.24 + .72 * fil) * (.7 + .3 * (1. - smoothstep(0., .25, gap)));
            // Indigo negative space, a close halo and one quiet ribbon behind.
            float3 col = float3(.006, .004, .024) + float3(.012, .018, .12) * exp(-max(away, 0.) * 11.);
            float C = .5 + .33 * sin(2. * t + 2.4) - .07 * sin(5. * t), w = .03 + .02 * sin(3. * t + 1.);
            col += float3(.045, .018, .24) * (1. - smoothstep(w - e, w + e, abs(y - C)));
            col = mix(col, silk, body);
            // Magenta catches selected folds; tracers taper from cyan to pink-white.
            float k = .5 + .5 * cos(2. * t - .7), ph = fract(3. * uv.x + .2);
            col += magenta * .7 * k * k * k * (1. - smoothstep(0., .014 + e, abs(y - B)));
            float comet = smoothstep(.35, .97, ph) * (1. - smoothstep(.985, 1., ph));
            float tr = comet * (1. - smoothstep(.004, .012 + e * 1.2, abs(y - mix(A, B, .3))));
            col = mix(col, mix(float3(.12, .75, 1.1), float3(1.2, 1.02, 1.16), ph * ph * ph), tr);
            // Emitter discs fade to their mean; panel joints fade by coverage.
            float aa = clamp(fm / pitch * .5, .04, .5);
            float led = 1. - smoothstep(.36 - aa, .36 + aa, length(fract(g) - .5));
            float2 pm = (.5 - abs(fract(float2(u * 36., v * 3.)) - .5)) * float2(R * twoPi / 36., 1.4);
            float seam = max((1. - smoothstep(.005, .005 + fx, pm.x)) * .014 / (.014 + fx),
                             (1. - smoothstep(.005, .005 + fz, pm.y)) * .014 / (.014 + fz));
            col *= mix(mix(.42, 1.5, led), .87, blur) * (1. - .7 * seam);
            col *= .96 + .08 * hash(float2(min(floor(u * 36.), 35.), floor(v * 3.)), 244u);
            a.emission = min(col*1.63, float3(1.7)) * mix(.75, 1., facing) * mix(.22, 1., l.dusk) * mix(1., .88, l.night);
        }
    } else if (m == 245) { // Restaurant glass: ray meets the ceiling, floor or inner core
        a.albedo = float3(.018, .023, .028); a.glass = .48; a.rough = .05;
        if (rest && h > 1. && h < 3.35) {
            float dd = max(run * run, 1e-4), b = min(dot(q, d.xy), -1e-3), rc = max(R - 3.4, .5);
            float disc = b * b - dd * (R * R - rc * rc);
            float tw = disc > 0. ? (-b - sqrt(disc)) / dd : -2. * b / dd;
            float tc = max(d.z > 0. ? (3.25 - h) / max(d.z, 1e-4) : (h - .1) / max(-d.z, 1e-4), 0.);
            float hit = min(tw, tc), ih = h + d.z * hit;
            float2 iq = q + d.xy * hit;
            float dep = R - length(iq), ia = fract((atan2(iq.y, iq.x) / twoPi + .5) * 36.) - .5;
            float room = mix(.05, .24, smoothstep(.2, 2.9, ih)) * (.72 + .28 * cos(ia * twoPi)); // core wall
            if (tc < tw) room = d.z > 0. ? .09 + .22 * exp(-((dep - 1.6) * (dep - 1.6) * 6. + ia * ia * 22.))
                                         : .04 + .06 * exp(-max(dep, 0.));
            // Pendants hang 1.2 m behind the glass in some occupied suites.
            float tp = 1.2 / max(-dot(rad, d.xy), .12), ps = max(fp * .6, .02);
            float2 pq = q + d.xy * tp;
            float px = (fract((atan2(pq.y, pq.x) / twoPi + .5) * 36.) - .5) * R * twoPi / 36.;
            float pr = length(float2(px, (h + d.z * tp - 2.3) * 1.3));
            float hung = step(.45, hash(float2(grp, fl + 60.), 245u)) * (tp < hit ? 1. : 0.);
            float lamp = hung * (.55 * (1. - smoothstep(.12 - ps, .12 + ps, pr)) + .07 * exp(-pr * pr * 7.));
            float3 inside = suite * level * warm * (room * 1.53 + 1.61*lamp);
            inside += (1. - suite) * float3(.35, .56, .88) * room * .14; // cool, unoccupied floors
            a.emission = inside * (1. - .8 * pow(1. - facing, 5.)) * mix(.07, 1., l.dusk);
        }
    } else if (m == 246) { // Aviation lamp
        a.albedo = float3(.32, .018, .012); a.glass = .5; a.rough = .2;
        a.emission = float3(1.2, .03, .012) * (.45 + .55 * facing) * mix(.2, 1., l.dusk);
    } else if (m == 239) { // Equipment glass
        a.albedo = float3(.022, .027, .033); a.glass = .54; a.rough = .12;
        // Pairs of cabinet doors behind the drum, with isolated service corridors.
        float story = floor((p.z-35.) / 4.5625);
        float sill = p.z - 35. - story*4.5625;
        float g = u*48.+dot(d.xy,float2(rad.y,-rad.x))*1.37;
        float seed = hash(float2(floor(g*.5),story),239u);
        float screen = smoothstep(.04,.11,fract(g))*(1.-smoothstep(.89,.96,fract(g)));
        float vent = mix(1.,.57,step(.65,fract(sill*7.5))*(1.-smoothstep(.018,.14,fp)));
        float corridor = smoothstep(1.6,1.96,sill) * (1.-smoothstep(3.48,4.26,sill));
        float3 source = mix(float3(.41,.72,1.),float3(1.,.677,.394),step(.84,seed));
        a.emission = l.dusk * (float3(.004,.007,.012) +
            source * smoothstep(.679,.971,seed) * (.036+.165*corridor)*screen*vent);
        a.glass = .46;
    } else if (m >= 240 && m <= 243) { // Fascia, structure and concrete
        a.albedo = m == 240 ? float3(.68, .66, .60) : (m == 241 ? float3(.34, .35, .36) :
                  (m == 242 ? float3(.10, .11, .12) : float3(.43, .42, .39)));
        a.rough = m == 240 ? .62 : (m == 241 ? .48 : (m == 242 ? .38 : .9));
        a.albedo *= .97 + .05 * hash(float2(bay, floor(p.z / 3.5)), id) + .015 * sin(th * 9. + p.z * .13);
        // Pearl cove below the screen, faint LED spill above it, warm bounce on occupied eaves.
        float cove = smoothstep(163.8, 166.5, p.z) * (1. - smoothstep(166.62, 166.8, p.z));
        float3 lit = float3(.72, .87, 1.) * .17 * cove * (.55 + .45 * clamp(-n.z, 0., 1.));
        if (p.z > 170.8) lit += float3(.035, .045, .17) * exp(-(p.z - 170.8) * 1.8);
        if (rest && n.z < -.5) lit += warm * suite * level * .10;
        a.emission = a.albedo * lit * l.dusk;
        if (p.z > 108. && p.z < 144.) { // Open gallery: cool fill and two service lamps per level
            // Two hooded fixtures bolted to each ring at opposing azimuths.
            float cell = clamp(floor((p.z-109.45)/5.1),0.,6.);
            float dz = p.z - (111.92+cell*5.1);
            float angle = th - (cell*.39269908 + .78539816);
            float across = R*sin(angle);
            float side = abs(R*cos(angle))-4.26;
            float pool = exp(-.76*across*across-.19*side*side-abs(dz)*(dz>0. ? 1.42 : .67));
            a.emission += (a.albedo*.47+.146)*l.dusk*
                (float3(.039,.065,.104) + float3(1.,.67,.319)*.89*pool);
        } else if (p.z>34. && p.z<108.) {
            float lip = exp(-3.71*abs(fmod(p.z-30.4375,4.5625)-1.45));
            a.emission += a.albedo*l.dusk*float3(.014,.030,.063)*(.28+lip);
        } else if (rest) {
            float rim = exp(-6.*abs(h-.98));
            a.emission += float3(.067,.103,.153)*l.dusk*rim;
        } else if (p.z > 171.) {
            a.emission += a.albedo*l.dusk*float3(.025,.045,.096);
        }
    }
    return a;
}

// Tile, stock brick and pub glass on Whitfield and Cleveland Streets.
inline Finish fitzroviaFinish(float3 p, float3 n, float3 d, int m, uint id, float fp, thread const Day &l) {
    Finish a = {float3(.66,.63,.57),float3(0.),0.,.43};
    float2 tangent = abs(n.z) < .94 ? normalize(float2(n.y,-n.x)) : float2(1.,0.);
    float2 st = float2(dot(p.xy,tangent),p.z);
    float fine = 1.-smoothstep(.021,.19,fp);
    if (m <= 250) {
        bool brick = m==250;
        float2 unit = brick ? float2(.224,.076) : float2(.205,.136);
        float2 uv = st/unit;
        if (brick) uv.x += .5*fmod(floor(uv.y),2.);
        float2 edge = min(fract(uv),1.-fract(uv))*unit;
        float grout = (1.-smoothstep(.002,.005+fp*.55,min(edge.x,edge.y))) * fine;
        float variation = hash(floor(uv),id);
        float3 clay = mix(float3(.234,.115,.057),float3(.504,.335,.18),variation);
        float3 ceramic = (m==248 ? float3(.012,.105,.075) : float3(.71,.61,.417))*(.8+.24*variation);
        float3 tile = brick ? clay : ceramic;
        float3 joint = brick ? float3(.36,.296,.234) : float3(.125,.123,.096);
        a.albedo = mix(tile,joint,.68*grout) * (.85+.2*noise(st*.6)) * (.62+.38*smoothstep(.22,.71,p.z));
        a.glass = brick ? 0. : .155*(1.-grout);
        a.rough = brick ? .82 : .19;
        if (!brick && p.z>2.94 && p.z<4.2)
            a.emission = tile * float3(.51,.325,.172)*l.dusk*smoothstep(2.94,3.74,p.z);
    } else if (m==251) {
        a.albedo = float3(.009,.059,.043); a.glass=.066;
    } else if (m==252) {
        float depth = 2.2/max(.27,abs(dot(n,d)));
        float u = st.x+depth*dot(d.xy,tangent), v = p.z+depth*d.z;
        if (id != 31912u) { // Keep the back-bar display at the Carpenters Arms.
            float x=fract(u*.316 + hash(float2(id,0.),id))-.5;
            float light=1.-smoothstep(.093,.142,length(float2(x*2.8,v-2.31)));
            float cord=step(2.31,v)*(1.-smoothstep(.006,.013,abs(x)));
            float counter=smoothstep(.65,.72,v)*(1.-smoothstep(1.09,1.11,v));
            float board=step(abs(x+.21),.125)*step(abs(v-1.78),.32);
            float chalk=board*gridLine(v*9.,.094,fp*6.)*step(abs(x+.22),.079);
            float tile=max(gridLine(u*5.1,.018,fp*2.),gridLine(v*8.3,.022,fp*4.));
            float glow=.157+.172*smoothstep(.8,2.26,v);
            float wall=glow*(1.-.29*tile)*(1.-.95*board)*(1.-cord);
            float led=1.-smoothstep(.024,.046,abs(v-1.097));
            float3 tint=(id==16949u) ? float3(1.,.463,.134) : float3(1.,.69,.394);
            a.albedo=float3(.081,.047,.03);
            a.emission=(wall*(1.-counter*.89)+chalk*.43+led*.57+light*1.54)*tint*(.36+.83*l.dusk);
            a.glass=.207; a.rough=.091;
            return a;
        }
        float cell = fract(u*6.25), row = fract(v*2.51);
        float shade = hash(floor(float2(u*6.25,v*2.51)),id);
        float glass = smoothstep(.13,.22,cell)*smoothstep(.18,.3,row)*(1.-smoothstep(.83,.95,cell));
        float bottles = smoothstep(.17,.2,row)*(1.-smoothstep(.58,.69,row))+.32*step(.36,cell)*step(cell,.63)*step(row,.84);
        float shelf = step(.13,row) * (.19+.38*(1.-bottles*glass)*shade);
        float bar = (1.-smoothstep(.66,1.04,abs(v-1.97)))*shelf;
        float pendant = length(float2(fract(u*.525)-.5,(v-2.62)*.75));
        float bulb = 1.-smoothstep(.052,.119,pendant);
        a.albedo = float3(.079,.041,.015);
        a.emission = (.08+bar+bulb*1.1)*float3(1.,.459,.122)*(.37+.76*l.dusk);
        a.glass=.233; a.rough=.079;
    } else if (m==253) {
        a.albedo=float3(.79,.7,.54);
        a.emission=(id==3117u ? float3(1.1,.835,.551) : float3(1.,.63,.246))*(.24+1.67*l.dusk);
    } else if (m==254) {
        a.albedo=float3(.66,.357,.079); a.glass=.272; a.rough=.216;
        a.emission=a.albedo*.218*l.dusk;
    } else {
        a.albedo=float3(.841,.782,.633); a.emission=a.albedo*.081*l.dusk;
    }
    return a;
}

// Materials 104–247 correspond to bank_forms.py, mansion.py, poultry.py, ned.py, wren.py cheapside.py and press.py. Stone and metal
// use real turns for the principal highlights. Fade the finer detail over distance.
inline Finish bankSurface(float3 p, float3 n, float3 d, int m, uint id, float fp, thread const Day &l) {
    if (m>=248) return fitzroviaFinish(p,n,d,m,id,fp,l);
    // Stock, soot-darkened stock, red dressings and buff engineering brick.
    // Filter the bed and vertical joints independently of the larger rain stains.
    if (m>=167 && m<=170 && id>=61800u && id<63000u && p.x> -1150. && p.x< -140. && p.y> -1700. && p.y< -720.) {
        float2 st=abs(n.z)<.96 ? float2(dot(p.xy,normalize(float2(n.y,-n.x))),p.z) : p.xy;
        float fine=1.-smoothstep(.025,.145,fp);
        float2 unit=st/float2(.225,.076);
        unit.x+=.5*fmod(floor(unit.y),2.);
        float3 clay=m==167 ? float3(.352,.263,.171) : m==168 ? float3(.201,.15,.102) :
                    m==169 ? float3(.255,.079,.041) : float3(.566,.461,.312);
        float patch=noise(st*float2(.493,.283));
        float wash=noise(st*float2(2.15,.152));
        float age=.66+.23*patch+.21*wash+.17*rand(id);
        float variation=hash(floor(unit),id);
        float bed=max(gridLine(unit.y,.058,fp*8.5),gridLine(unit.x,.021,fp*3.));
        float3 brick=clay*age*(1.+.61*(variation-.5)*fine);
        float3 mortar=float3(.48,.427,.359)*(.79+.18*wash);
        float3 surface=mix(brick,mortar,.52*mix(.15,bed,fine));
        return Finish{surface*(.82+.18*smoothstep(.1,1.6,p.z)),surface*.024*l.dusk,.019,.76};
    }
    // Deep green ceramic on the Legacy wings and the reception desk.
    // Keep the narrower, warmer Fitzrovia pub tiles local to those streets.
    if (m==213 && id>=60451u && id<=60465u) {
        float2 tangent = abs(n.z)<.94 ? normalize(float2(n.y,-n.x)) : float2(1.,0.);
        float2 st=float2(dot(p.xy,tangent),p.z);
        float2 module=float2(.136,.314);
        float2 uv=st/module;
        float2 edge=min(fract(uv),1.-fract(uv))*module;
        float fine=1.-smoothstep(.019,.126,fp);
        float mortar=(1.-smoothstep(.001,.004+fp*.51,min(edge.x,edge.y)))*fine;
        float relief=1.+.093*cos(uv.x*12.56637)*fine;
        float3 glaze=float3(.015,.106,.086)*relief*(.89+.21*hash(floor(uv),id)*fine);
        return Finish{mix(glaze,float3(.09,.119,.109),mortar),float3(0.),.186*(1.-mortar),.19};
    }
    // Weathered undersides. Diffuse ribs and plate seams remain visible
    // while turning, without a reflected second road above the traffic.
    if (m==228 && (id==58200u || id==58201u) && n.z<-.96) {
        float2 uv=float2(p.x*.4167,p.y*.725);
        float joint=max(gridLine(uv.x,.015,fp*.42),gridLine(uv.y,.024,fp*.73));
        float soot=.825+.185*noise(p.xy*.36)+.084*noise(p.xy*6.6);
        return Finish{float3(.104,.116,.128)*soot*(1.-.49*joint),float3(0.),0.,.863};
    }
    if (id==60621u || id==60622u) {
        if (m==247) return Finish{float3(.663,.685,.72),float3(1.47,1.56,1.61),0.,.31};
        if (m==228) return Finish{float3(.051,.054,.062),float3(.014,.016,.019),0.,.74};
        if (m==190 || m==222 || m==182) {
            float2 q=float2(p.x,p.z);
            float2 lines=q*float2(.434,.747);
            float joint=max(gridLine(lines.x,.01,fp*.44),gridLine(lines.y,.004,fp*.76));
            float3 colour=m==190 ? float3(.211,.202,.184) :
                     m==182 ? float3(.361,.329,.262) : float3(.481,.467,.44);
            colour*=(.78+.162*noise(q*1.542)+.106*noise(q*float2(5.6,.31)))*(1.-.308*joint);
            float wash=.35+.65*pow(.5+.5*cos((p.x+1380.3)*1.36),3.);
            return Finish{colour,colour*(.049+.105*wash)*(.66+.34*l.dusk),0.,.78};
        }
    }
    // Light grazing the inner ironwork at Blackfriars. Use the physical
    // ribs for the silhouette. Preserve the stone lip and gold mouldings.
    if (id==60614u && (m==184 || m==190 || m==228)) {
        float3 coat=m==184 ? float3(.284,.026,.025) :
                    m==190 ? float3(.161,.188,.203) : float3(.042,.046,.062);
        float band=.5+.5*cos(.107*p.y+.22*p.z);
        float3 wash=mix(float3(.247,.016,.025),float3(.148,.031,.087),band);
        float level=m==228 ? .62 : m==190 ? .47 : .84;
        float paint=.935+.111*noise(float2(p.x+p.y*.45,p.z+p.x*.19)*6.1);
        return Finish{coat*paint,wash*(level*paint*l.dusk),.039,.64};
    }
    float2 e = float2(.983826,.179123);
    float2 v = p.xy - float2(-227.81,401.035);
    float2 q = float2(dot(v,e),dot(v,float2(-e.y,e.x)));
    float s = abs(n.z)<.96 ? dot(p.xy,normalize(float2(n.y,-n.x))) : p.x;
    float2 st = abs(n.z)<.96 ? float2(s,p.z) : q;
    float2 tex = float2(p.x+p.y*.68,p.z+p.y*.39);
    float fine = 1.-smoothstep(.014,.12,fp);
    Finish a={float3(.3),float3(0),0.,.5};
    // The Elephant to Waterloo. Keep lighting changes on these surveyed plots.
    // Shallow reflections on the glass guards, bronze anodising at One,
    // the yellow slab nosing at Highpoint and grey-green spandrels at Lambeth.
    if (id>=61720u && id<=61735u && p.x> -2400. && p.x< -1000. && p.y> -2100. && p.y< -535.) {
        if (id==61735u && (m==226 || m==227 || m==217)) {
            float3 letters=m==226 ? float3(.91,.034,.016) :
                m==227 ? float3(1.,.244,.009) : float3(.96,.683,.045);
            return Finish{letters,letters*(.16+.62*l.dusk),.092,.43};
        }
        if (m==227 && id<=61721u) {
            float3 metal=id==61720u ? float3(.96,.542,.037) : float3(.476,.284,.116);
            return Finish{metal*(.93+.091*noise(st*float2(5.3,.316))),metal*l.dusk*.026,.148,.284};
        }
        if (m==207) {
            float cut=.89+.106*noise(st*.62);
            return Finish{float3(.079,.143,.164)*cut,float3(.009,.014,.017),.34,.163};
        }
        if (m==235) {
            float2 cell=float2(3.42,3.23);
            float plinth=5.;
            switch (id) {
                case 61720u: cell=float2(3.61,3.008); plinth=5.4; break;
                case 61721u: cell=float2(3.32,3.148); plinth=5.12; break;
                case 61722u: cell=float2(3.08,2.93); plinth=4.73; break;
                case 61723u: cell=float2(3.56,2.991); plinth=10.9; break;
                case 61724u: cell=float2(2.43,2.982); plinth=5.15; break;
                case 61725u: cell=float2(3.21,3.1); break;
                case 61726u: cell=float2(2.03,3.177); break;
                case 61727u: cell=float2(2.55,3.77); plinth=6.4; break;
                case 61731u: cell=float2(3.62,4.03); plinth=6.2; break;
            }
            float2 xy=(st-float2(0.,plinth))/cell;
            float2 room=floor(xy);
            float chance=hash(room,id);
            float shade=hash(room.yx+float2(1.,5.),id+17u);
            float2 parallax=float2(dot(d.xy,float2(n.y,-n.x)),d.z)*.32/max(.28,abs(dot(n,d)));
            float2 uv=fract(xy+parallax);
            float fold=.73+.27*cos(uv.x*53.+shade*7.)*fine;
            float blinds=1.-smoothstep(.0,.029,uv.y-.40-.61*shade);
            float drape=smoothstep(.25,.41,abs(uv.x-.5)+.26*chance)*fold;
            float soft=.71+.23*noise(st*.36);
            bool office=id==61727u || id==61731u;
            float3 pane=id==61725u ? float3(.106,.212,.203) : id==61722u ? float3(.125,.197,.254) :
                 id==61720u ? float3(.019,.083,.112) : float3(.049,.096,.13);
            float3 curtain=mix(float3(.248,.221,.19),float3(.176,.207,.224),shade);
            float3 colour=mix(pane,curtain,office?.14:.58*step(.48,shade)*drape)*soft;
            float3 lamp=mix(float3(1.,.593,.293),float3(.688,.826,1.),office?.47+.5*shade:shade*.58);
            float on=office ? smoothstep(.47,.77,chance) : smoothstep(.61,.94,chance);
            float glow=on*(.143+.391*blinds)*(.98-.48*drape)*(.27+.73*l.dusk)*soft;
            return Finish{colour,lamp*glow+pane*.094,.205+.087*shade,.093+.091*chance};
        }
    }
    // The two Wren churches and the Cheapside shopfronts. The warm
    // floodlights fall away between projecting cornices and pilasters.
    // Fleet Street. Separate the polished black glass and stainless steel of
    // the Express from recessed timber sashes on earlier, narrower plots.
    // Westminster. Ashlar blocks, patinated copperwork, dials and painted iron.
    // The equipment drum, restaurant and Centre Point have very different
    // glazing. Expose one room at a time behind the actual moulded frames.
    if (m >= 239 && m != 247 && id >= 3080 && id < 3200 && abs(p.x + 3769.82) < 11. && abs(p.y - 1278.65) < 11.)
        return btTower(p,n,d,m,id,fp,l);
    if (m >= 239) {
        if (m == 239 || m == 245) {
            bool diner = m == 245;
            float slope = max(.2,abs(dot(n,d)));
            float depth = diner ? 2.9 : 1.85;
            float2 uv = st + float2(dot(float2(n.y,-n.x),d.xy),d.z)*depth/slope;
            float slot = fract(uv.x*.455);
            float3 pane = diner ? float3(.087,.132,.151) : float3(.048,.102,.13);
            float bay = hash(float2(floor(uv.x*.455),floor(p.z*.303)),id);
            float room = smoothstep(.02,.08,slot)*smoothstep(.02,.08,1.-slot);
            float shade = (1.-.43*step(.77,fract(uv.y*3.5))*fine);
            float glow = room * shade * (diner ? .025+.42*smoothstep(.32,.93,bay) : .009+.16*smoothstep(.83,.95,bay));
            float band = fract(uv.y * .294);
            glow *= mix(1.,.29,smoothstep(.74,.81,band));
            a.albedo = pane * (.61+.36*bay);
            a.emission = mix(float3(1.,.60,.286),float3(.46,.74,1.),diner ? .04 : bay)*glow*l.dusk;
            a.glass = (diner ? .37:.52) * (1.-.55*l.dusk*glow);
            a.rough = .09;
        } else if (m == 246 || m == 247) {
            a.albedo = m==246 ? float3(.46,.013,.006):float3(.81,.786,.68);
            a.emission = m==246 ? float3(2.94,.015,.003):float3(1.41,1.27,1.04)*l.dusk;
        } else {
            float grain = .89+.067*noise(tex*.87)+fine*(hash(floor(tex*39.),id)-.5)*.18;
            a.albedo = (m==240 ? float3(.70,.719,.725) :
                         m==241 ? float3(.355,.393,.422) :
                         m==242 ? float3(.041,.048,.057) :
                         float3(.674,.625,.531))*grain;
            if (m==243) {
                float stain = noise(float2(s*1.49,p.z*.153));
                a.albedo *= .93+.085*stain;
            } else {
                a.glass = m == 242 ? .082:.146;
                a.rough = .286;
            }
        }
        return a;
    }
    if (m >= 230) {
        float2 market = p.xy-float2(15.49,331.19);
        float2 avenue = float2(dot(market,float2(.96769,-.25215)),dot(market,float2(.25215,.96769)));
        if (m == 230) {
            // Wired roof glass. Sky light diffuses through it from above.
            float2 w = abs(n.z)>.91 ? avenue : st;
            float seam = max(gridLine(w.x*1.163,.018,fp),gridLine(w.y*1.53,.014,fp));
            float age = .76+.15*noise(w*.464)+.13*hash(floor(w*1.16),id);
            float sky = (n.z<.01?1.:.23) * (.34+.66*abs(n.z));
            a.albedo = float3(.265,.42,.491)*age;
            a.emission = mix(float3(.927,1.17,1.28),float3(.112,.16,.284),l.dusk)*age*sky;
            a.albedo *= 1.-.81*seam;
            a.emission *= 1.-.91*seam;
            a.glass=.135;
        } else if (m == 231 || m == 235) {
            // Parallax through the panes onto shelves or the upstairs curtains.
            float depth = (m==231?.61:1.19)/max(.23,abs(dot(n,d)));
            float2 inside = st + float2(dot(d.xy,float2(n.y,-n.x)),d.z)*depth;
            float u = inside.x, v = inside.y;
            float lum = .46+.54*hash(float2(floor(u*.39),floor(v*.26)),id);
            float3 tint = mix(float3(1.,.726,.41),float3(1.,.503,.226),hash(float2(id,3),13));
            if (p.x < -2900. && p.y>80.) {
                float mood = rand(id*11u);
                tint = mix(tint,float3(.465,.69,.996),.68*smoothstep(.47,.92,mood));
                lum *= .33+.63*smoothstep(.05,.67,rand(id/9u));
            }
            float light = .256 + .26*noise(inside*.77);
            if (m == 231 && p.z<4.) {
                float2 slot=float2(u*7.9,(v-.42)*2.32);
                float2 loc=fract(slot);
                float stock=hash(floor(slot),id);
                int kind = int(id % 5u);
                if (kind==1 || kind==3) {
                    // Thin irregular book spines, spine labels and shelf ends.
                    float col=u*13.;
                    float spine=hash(float2(floor(col),floor(slot.y)),id);
                    float3 binding=mix(float3(.047,.162,.124),float3(.419,.051,.034),spine);
                    binding=mix(binding,float3(.651,.35,.134),step(.76,spine));
                    float cover=step(.07,fract(col))*step(loc.y,.52+.35*spine);
                    float band=1.-smoothstep(.031,.07,abs(loc.y-.418));
                    tint=mix(tint,(binding+band*.273)*1.43,cover*.967);
                }
                float neck=abs(loc.x-.5);
                float height=.45+.31*stock;
                float body=(1.-smoothstep(height-.06,height+.05,loc.y))*
                    (1.-smoothstep(.19,.36,neck+.145*step(height-.2,loc.y)));
                float shelf = gridLine(slot.y,.073,fp*1.65);
                float shine = (1.-smoothstep(.038,.141,abs(loc.x-.347)))*body;
                float shade = 1.-smoothstep(2.56,2.82,v);
                if (kind==0 || kind==4) {
                    light += shade*(.337-.614*body+.218*shine-.29*shelf)*(.39+.61*fine);
                } else if (kind==2) {
                    float frame = max(gridLine(u*.98,.039,fp),gridLine(v*.753,.043,fp));
                    light *= .24+.57*noise(inside*.82) + .47*frame;
                    tint = mix(tint,float3(.092,.131,.142),.46);
                } else light += shade*(.216-.417*shelf);
                if (kind==0 || kind==4) tint = mix(tint,float3(.55,.812,.513),step(.69,stock)*body*.61);
                light += .838*(1.-smoothstep(.01,.17,length(float2(fract(u*.88)-.5,v-2.26))));
                light *= 1.-.77*gridLine(u*.68,.026,fp);
            } else {
                light *= (.72+.27*sin(inside.x*16.))*(1.-.21*fine*gridLine(v*9.5,.16,fp*5.));
            }
            a.albedo=float3(.065,.043,.033)*(lum+.27);
            a.emission=tint*lum*max(.018,light)*(m==231 ? .293+.39*l.dusk : .113+.48*l.dusk);
            if (m==235 && id>=62700u && id<62957u && p.x> -1150. && p.x< -140. && p.y> -1700. && p.y< -720.) {
                float occupied=smoothstep(.39,.78,rand(id));
                float shade=rand(id+231u);
                a.albedo=mix(float3(.032,.047,.058),float3(.14,.126,.107),shade);
                a.emission*=mix(.054,1.33,occupied)*mix(float3(1.),float3(.62,.85,1.38),shade);
            }
            a.glass = m==231 ? .163 : .241;
            a.rough = .093;
        } else if (m == 232) {
            float roll=gridLine((p.x+p.y*.862)*2.2,.043,fp*1.23);
            a.albedo=float3(.544,.596,.623)*(.94+.116*noise(p.xy*.51)-.37*roll);
            a.glass=.143;
        } else if (m == 233) {
            a.albedo=float3(.925,.823,.68);
            a.emission=float3(1.,.646,.338)*(1.27+1.46*l.dusk);
            a.glass=.035;
        } else if (m == 234) {
            float2 cell=avenue/float2(.264,.165);
            cell.x+=.5*floor(cell.y);
            float2 edge = min(fract(cell),1.-fract(cell));
            float bevel=1.-smoothstep(.021-fp,.057+fp,min(edge.x,edge.y));
            float seed = hash(floor(cell),id);
            a.albedo=mix(float3(.208,.144,.096),float3(.471,.406,.306),seed)
                *(1.-.49*bevel)*(.91+.21*noise(p.xy*12.));
            a.glass=.048+.093*seed;
        } else if (m == 238) {
            a.albedo = float3(.467,.273,.24)*(.76 + .36*noise(st*2.3)+.27*noise(st*57.)*fine);
            a.glass = .089;
        } else if (m == 237) {
            float back = s + dot(d.xy,float2(n.y,-n.x))*4.1/max(.32,abs(dot(d,n)));
            float interior = p.z + d.z*3.72/max(.32,abs(dot(d,n)));
            float strip=gridLine(interior*.366,.051,fp*.25) * gridLine(back*.33,.359,fp*.17);
            float glass = 1.-max(gridLine(s*.864,.021,fp*.5),gridLine(p.z*.322,.018,fp*.21));
            a.albedo=float3(.048,.092,.117) * (.73+.38*glass);
            a.emission = float3(1.,.717,.428)*(.081+.085*noise(float2(back,interior))+.496*strip)
                * (.334+.69*l.dusk)*glass;
            if (p.x > -3900. && p.x < -3580. && p.y > 1198. && p.y < 1381.) {
                // Occupied and dark office bays, ceiling rails and lobby partitions.
                float seed=hash(float2(floor(s*.139),floor(p.z*.313)),id/3u);
                float screen=gridLine(back*.382,.019,fp*.43);
                float3 mixLight=mix(float3(1.,.858,.72),float3(.491,1.,1.81),seed);
                a.emission*=mixLight*(1.-.83*screen)*mix(.22,1.24,smoothstep(.13,.46,seed));
                if(p.z < 4.) {
                    float louvers=gridLine(back*4.1,.226,fp*2.3);
                    float timber=step(.632,seed)*smoothstep(.23,.65,interior);
                    a.emission=mix(a.emission,float3(.204,.08,.017)*(.29+.8*l.dusk)*(.29+.71*louvers),timber);
                }
            }
            a.glass=.241*glass;
        } else if (m == 236) {
            float2 tile=float2(s*4.59,p.z*7.22);
            tile.x+=.5*floor(tile.y);
            float lap = max(gridLine(tile.y,.047,fp*5.),gridLine(tile.x,.032,fp*2.55));
            a.albedo=float3(.353,.112,.059)*(.65+.39*hash(floor(tile),id)-.3*lap);
            a.glass=.043;
        }
        return a;
    }
    if (m >= 221) {
        if (m == 221) {
            // Lead roof rolls and staggered sheet laps.
            float2 sheet = float2(s*.915,p.z*1.493);
            float seam = max(gridLine(sheet.x,.023,fp*.5),gridLine(sheet.y,.032,fp*.81));
            a.albedo = float3(.209,.239,.257)*(.803+.29*hash(floor(sheet),id)+.116*noise(st*3.))*(1.-.47*seam);
            a.glass = .072;
            a.emission = a.albedo * l.dusk * .118;
        } else if (m == 225) {
            float row = p.z*2.34;
            float block = s+.5*floor(row);
            float mortar = max(gridLine(row,.044,fp),gridLine(block,.021,fp*.6));
            a.albedo = float3(.158,.165,.117)*(.53+.34*noise(st)+.38*hash(float2(block,row),id))*(1.-.34*mortar);
            a.glass = .13;
        } else if (m>=227) {
            a.albedo = m==227 ? float3(.393,.444,.476) : m==228 ? float3(.038,.051,.062) : float3(.142,.177,.206);
            a.glass = m==227 ? .181 : .06;
            // The two painted plate girders face different streets.
            if ((id==61560u || id==61563u) && p.y>3520. && m<229) {
                float streak=noise(st*float2(6.31,.181));
                float3 body=id==61560u ? float3(.173,.48,.532) : float3(.048,.084,.206);
                if (m==227) a.albedo=body*(.761+.34*streak+.14*noise(st*1.7));
                else if (p.z>6.) a.albedo=float3(.024,.074,.096)*(.78+.31*streak);
                a.glass=.049;
            }
            if (id==61564u && m==228 && p.y>3250.) {
                a.albedo=float3(.025,.109,.166)*(.739+.359*noise(st*float2(4.1,.218)));
                a.glass=.078;
                a.emission=a.albedo*l.dusk*.137;
            }
            a.rough = .164;
        } else {
            a.albedo = m==222 ? float3(.849,.806,.692) : m==223 ? float3(.312,.025,.061) :
                       m==224 ? float3(.016,.179,.099) : float3(.737,.024,.021);
            if (id==61561u && m==223 && p.y>3200.) {
                float2 unit=st*float2(2.127,4.31);
                unit.x+=.5*fmod(floor(unit.y),2.);
                float grout=max(gridLine(unit.x,.009,fp),gridLine(unit.y,.021,fp*2.));
                a.albedo=mix(float3(.141,.012,.023),float3(.232,.029,.043),hash(floor(unit),id));
                a.albedo=mix(a.albedo,float3(.48,.331,.286),grout*.339*fine);
                a.glass=.064;
                a.rough=.228;
            }
            if (id==61541u && m==224 && p.x < -7600.)
                a.albedo=float3(.012,.053,.032);
            a.albedo *= .92+.14*noise(st*7.);
            a.emission = a.albedo * l.dusk * (m==226 ? .28 : .091);
        }
        return a;
    }
    if(m>=211) {
        if(m==220){a.albedo=float3(.81,.837,.888);a.emission=float3(1.46,.048,.074)*l.dusk;return a;}
        if(m==219){a.albedo=float3(.69,.04,.037);a.emission=float3(1.66,.031,.03)*l.dusk; return a;}
        float2 uv=abs(n.z)>.91 ? p.xy : float2(s,p.z);
        float age=.92+.12*noise(uv*float2(3.1,.18))+.13*fine*(noise(uv*25.)-.5);
        float halo=.38+.42*noise(p.xy*.42)+.22*noise(uv*.13);
        if(m<=212) {
            float row=uv.y/.415;
            float joint=uv.x/.91+.5*fmod(floor(row),2.);
            float seams=max(gridLine(row,.029,1.1*fp),gridLine(joint,.014,.48*fp));
            float3 stone=(m==211 ? float3(.697,.523,.329) : float3(.49,.449,.377));
            a.albedo=stone*(.845+.268*hash(floor(float2(joint,row)),id))*age*(1.-.245*seams);
            a.emission=a.albedo*float3(1.,.677,.317)*l.dusk*halo*(m==211?(.341+.24*exp(-.14*abs(p.z-6.))+.14*exp(-.16*abs(p.z-48.))):.119);
        } else if (m==214) {
            a.albedo=float3(.956,.91,.799)*age;
            a.emission=float3(1.,.801,.57)*(.072+1.13*l.dusk);
        } else if (m==216) {
            float wave=noise(p.xy*float2(1.38,6.9));
            a.albedo=float3(.037,.286,.287)*(.65+.67*wave);
            a.glass=.27;
            a.emission=float3(.013,.214,.205)*l.dusk*(.56+.55*wave);
            if (id==60674u || id==60675u) {
                // The shallow woodland stream catches the sky and leaves.
                a.albedo=float3(.014,.062,.041)*(.64+.53*wave);
                a.glass=.417;
                a.emission=float3(.002,.006,.004)*l.dusk;
            }
        } else {
            a.albedo=(m==213?float3(.08,.201,.168):m==215?float3(.008,.061,.223):
                       m==217?float3(.982,.618,.124):float3(.047,.244,.191))*age;
            a.glass=m==217?.185:m==215?.012:.047;
            a.emission=a.albedo*l.dusk*(m==217?.472:m==215?.01:.15)*halo;
        }
        return a;
    }
    if(m>=196){
        float2 uv=abs(n.z)>.92 ? p.xy : float2(s,p.z);
        float fleck=noise(uv*27.)-.5;
        float age=.924+.069*noise(uv*float2(4.,.19))+.11*fine*fleck;
        if (m<=200) {
            bool stone=m==198;
            float row=uv.y/(stone?.481:.091);
            float joint=uv.x/(stone?1.119:.222)+.5*fmod(floor(row),2.);
            float seams=max(gridLine(row,.035,.5*fp/(stone?.481:.091)),gridLine(joint,.019,.43*fp/(stone?1.119:.222)));
            float3 base=m==196?float3(.329,.111,.062):m==197?float3(.319,.217,.138):stone?float3(.615,.564,.45):m==199?float3(.42,.183,.128):float3(.221,.161,.128);
            float bricks=hash(floor(float2(joint,row)),id);
            if(p.x < -1912.) {
                float soot=exp(-.55*abs(p.z-.44))*.27+.07;
                age*=1.-soot*noise(uv*float2(2.51,.206))-.092*noise(uv*.34);
                bricks=clamp(1.34*bricks-.17,.0,1.);
            }
            a.albedo=mix(base*(.78+.32*bricks),float3(.491,.457,.391),seams*(stone?.37:.48))*age;
            a.emission=a.albedo*float3(.985,.729,.462)*l.dusk*(.046+.17*exp(-.26*abs(p.z-4.)));
            a.glass=.011;
        } else if(m==201 || m==207){
            float suite=hash(float2(float(id),floor(p.z/4.)),129);
            float2 slope=float2(dot(d.xy,float2(-n.y,n.x)),d.z)/max(.24,abs(dot(d,n)));
            float2 back=uv+slope*.96;
            float curtain=smoothstep(.57,.84,hash(floor(back*float2(.57,.255)),id));
            float lit=m==207 ? .32*step(.57,hash(floor(p.xy*.21)+floor(p.z/3.8),id)) : smoothstep(.47,.62,hash(float2(float(id),3.),121));
            float stripe=gridLine(back.y*8.,.134,fp*6.8);
            float room=.61+.35*noise(back*.714)+.81*exp(-9.*abs(fract(back.y*.291)-.81));
            a.albedo=float3(.028,.046,.058)+float3(.037,.032,.024)*curtain;
            a.glass=.321-.148*lit*l.dusk;
            if(p.x < -1912.) {
                a.glass*=.673+.287*suite;
                if(p.y < -1000. && p.x > -2874.){
                    a.glass*=.46;
                    room*=.68;
                    a.albedo*=float3(.792,.763,.621);
                }
            }
            a.emission=mix(float3(1.,.597,.266),float3(.812,.919,1.),smoothstep(.586,.931,suite)) *
                      (.013+lit*.397)*room*l.dusk*(1.-curtain*(.32+.31*stripe));
        } else {
            a.albedo=m==202?float3(.019,.013,.011):m==203?float3(.694,.646,.542):
                m==204?float3(.075,.098,.117):m==205?float3(.007,.012,.016):
                m==206?float3(.562,.575,.591):m==208?float3(.329,.188,.066):
                m==209?float3(.688,.671,.615):float3(.081,.115,.082);
            a.albedo*=age;
            a.glass=m==205?.245:m==206?.507:m==208?.193:.036;
            a.emission=a.albedo*l.dusk*(m==206?.076:.041);
        }
        return a;
    }
    if (m>=171) {
        float2 uv=abs(n.z)>.95 ? p.xy : st;
        float grit=noise(uv*38.)-.5;
        float rain=noise(uv*float2(5.23,.173));
        float wear=.949+.064*rain+.106*fine*grit+.065*(noise(uv*1.47)-.5);
        float3 honey=float3(1.,.708,.411);
        float night=l.dusk;
        if(m<175) {
            bool brick=m==174;
            float row=uv.y/(brick?.089:.482);
            float course=uv.x/(brick?.226:1.047)+.5*fmod(floor(row),2.);
            float joints=max(gridLine(row,brick?.046:.013,fp*(brick?7.1:1.3)),gridLine(course,brick?.022:.007,fp*(brick?3.5:.5)));
            float part=hash(float2(course,row),31);
            float3 base=m==171?float3(.598,.556,.485):m==172?float3(.735,.696,.593):m==173?float3(.346,.328,.293):float3(.184,.067,.045);
            if(brick) base=mix(base*(.67+.55*part),float3(.37,.284,.202),.55*joints);
            if (brick && (id==61560u || id==61562u) && p.y>3480.) {
                float3 stock=mix(float3(.219,.137,.074),float3(.567,.391,.19),part);
                float wash=noise(uv*float2(2.51,.31));
                base=mix(stock*(.70+.39*wash),float3(.56,.485,.377),.61*joints);
                float up=exp(-.514*abs(p.z-4.25))*smoothstep(4.,4.27,p.z);
                a.emission=stock*float3(.84,.473,.153)*l.dusk*up;
            }
            // The large fired panels on the Walham Green station building
            // have much wider beds and more colour variation than stock brick.
            if (brick && (id==61541u || id==61542u) && p.x < -7600.) {
                float2 tile=float2((p.x+7702.03)*1.386,p.z*2.667);
                tile.x+=.5*fmod(floor(tile.y),2.);
                float kiln=hash(floor(tile),71);
                float seam=max(gridLine(tile.x,.007,fp),gridLine(tile.y,.015,fp*2.1));
                base=mix(float3(.413,.153,.069),float3(.62,.294,.146),kiln);
                base*=(1.-.38*seam)*(.916+.1*rain);
            }
            if(m==171) base*=(.957+.086*part)*(1.-.34*joints);
            if(p.x < -1912. && !brick){
                float run=noise(uv*float2(2.7,.141));
                base*= (.864+.18*part)*(.842+.221*run)*(1.-.15*joints);
                if(p.y < -1000. && p.x > -2890.) base*=float3(.958,.822,.681);
            }
            float dirt=.33*exp(-.62*abs(p.z-.5))+.108*exp(-.85*abs(p.z-15.9));
            a.albedo=base*wear*(1.-dirt*rain);
            float arch=.6+.4*pow(abs(sin(uv.x*.433)),4.);
            float lamp=.041+.14*exp(-.15*abs(p.z-4.))+.125*exp(-.43*abs(p.z-18.))+.148*exp(-.259*abs(p.z-34.));
            if(p.z>37.)lamp=.121+.17*exp(-.235*abs(p.z-43.));
            if (id>=2010 && id<=2018 && !brick) {
                // Wash each order from its foot and allow the soffits to stay in shadow.
                float2 radial = p.xy - float2(-959.,426.);
                float az = atan2(radial.y,radial.x) - .106;
                float fluting = .5+.5*cos(32.*az);
                float falloff = id==2011 ? exp(-abs(p.z-43.)*.109)+.79*exp(-abs(p.z-58.)*.308) :
                                .83*exp(-abs(p.z-18.)*.158)+.61*exp(-abs(p.z-32.)*.279)+.78*exp(-abs(p.z-42.)*.237);
                float grime = noise(uv*float2(4.21,.27));
                a.albedo *= (.877+.164*grime)*(m==173 ? .806 : 1.);
                lamp += falloff*(id==2011 ? .102+.204*(1.-fluting) : .243)*smoothstep(-.84,.05,n.z);
                if (p.z<12.) lamp *= .79;
                // Keep the colonnade dark behind the illuminated shafts.
                float radius = length(radial);
                if (id==2011 && p.z>41.9 && p.z<53.63) {
                    lamp *= .367+.873*smoothstep(16.86,19.58,radius);
                }
                float downlight = .82+.18*dot(n,normalize(float3(-.58,-.67,.41)));
                lamp *= downlight*(m==173?.691:1.06);
                arch = .87+.13*arch;
            }
            a.emission=a.albedo*mix(float3(1.,.864,.675),honey,.39*rain)*night*lamp*arch;
        } else if(m==175 || m==176) {
            // Oxidised lead with narrow standing seams around the dome.
            float2 radial=p.xy-float2(-959.,426.);
            float ribs=(atan2(radial.y,radial.x)-.106)*10.18592;
            float plate=hash(float2(ribs,floor(p.z*.51)),71);
            float seam=gridLine(ribs,.039,fp*.45);
            a.albedo=(m==176?float3(.246,.261,.262):float3(.244,.247,.243))*(.951+.023*plate+.039*rain)*wear;
            if(p.z>65. && id==2011) {
                float arc = atan2(p.z-65.5,1.127*length(radial))*11.42;
                float lap = gridLine(arc,.028,fp*.46);
                float course = hash(floor(float2(ribs,arc)),2011);
                a.albedo *= float3(.974,1.,1.029)*(.957+.193*course)*(1.11-.38*seam-.244*lap);
                if (m==176) a.albedo *= 1.48;
            }
            a.glass=(m==175 && id==2011)?.057:.117;
            a.emission=a.albedo*night*float3(.72,.811,1.)*(.105+.18*max(0.,n.z));
            if(id==2011 && p.z>65.)
                a.emission += a.albedo * night * float3(.763,.819,.892) *
                    (.025+.148*exp(-abs(p.z-65.7)*.15)+.163*exp(-abs(p.z-84.)*.58));
            if (id==2011 && p.z>65. && m==176) {
                // Pick out the raised lead rolls, letting the opposing side fall off.
                float edge=.47+.53*saturate(dot(n,normalize(float3(-.4,-.85,.22))));
                a.emission+=float3(.063,.061,.058)*edge*night;
            }
        } else if(m==177) {
            a.albedo=float3(.89,.505,.097)*wear;
            a.glass=.24;
            a.emission=float3(.468,.271,.065)*(.09+.63*night);
            if (id==60656u && p.z>60.) {
                // A local uplight reveals the folds on Justice. The old
                // all-round gold emission flattened the hands and the pans.
                float3 lamp=normalize(float3(-.761,.337,-.66));
                float facing=saturate(dot(n,lamp));
                float shine=pow(saturate(dot(reflect(d,n),lamp)),13.);
                a.emission=night*float3(.481,.259,.038)*(.083+.32*facing+.81*shine);
                a.glass=.138;
            }
        } else if(m==178) {
            a.albedo=float3(.013,.017,.019)*wear;a.glass=.053;
        } else if(m==179) {
            float2 panes=uv*float2(4.6,3.13);
            float bead=max(gridLine(panes.x,.032,fp*3.),gridLine(panes.y,.031,fp*2.));
            float var=.67+.33*hash(panes,33);
            a.glass=.201*(1.-bead);
            a.albedo=float3(.043,.067,.08)*var;
            a.emission=honey*(.084+.065*rain+.055*noise(uv*.5))*var*night*(1.-.727*bead);
        } else if(m==180 || m==181 || m==182) {
            a.albedo=(m==180?float3(.141,.059,.024):m==181?float3(.065,.082,.061):float3(.618,.552,.449))*wear;
            a.glass=m==182?.013:.075;
            if(m==181 && p.x < -1900.){
                float oxide=noise(uv*5.4);
                a.albedo=mix(float3(.082,.061,.041),float3(.054,.09,.073),oxide)*wear;
                a.glass=.049-.033*oxide;
            }
            a.emission=a.albedo*.179*night*honey;
        } else if(m<=190) {
            float3 base=m==183?float3(.006,.042,.029):m==184?float3(.322,.026,.018):m==185?float3(.013,.037,.076):m==186?float3(.448,.301,.124):m==187?float3(.693,.59,.404):m==188?float3(.072,.17,.203):m==189?float3(.294,.081,.069):float3(.252,.291,.283);
            a.albedo=base*wear;
            a.glass=m==188?.414:(m==186?.065:.008);
            a.emission=base*honey*night*(m==187?.49:.128);
        } else if(m==191 || m==192) {
            a.albedo=m==191?float3(.041,.069,.088):float3(.126,.096,.088);
            a.glass=m==191?.548:.406;
            float2 floors=float2(s*.38,p.z*.246);
            float glow=.068+.19*step(.62,hash(floors,71));
            // A single lit room behind each arch. Never vary its light by
            // the quantised tangent of individual fan triangles at Lord’s.
            if(id==54912u && m==191 && p.z<7.184)
                glow=.18+.03*cos(dot(p.xy-float2(-6129.03,2169.91),float2(.52,.31)));
            a.emission=honey*glow*night*(.27+.73*step(.82,fract(floors.y)));
        } else if(m==193) {
            a.albedo=float3(.85,.721,.521);a.emission=honey*(.205+1.92*night);
        } else if(m==194) {
            // Weathering runs down walls. Use the actual ground plane on lawns.
            float cover = abs(n.z)>.95 ? .29+.513*noise(p.xy*.57)+.19*noise(p.xy*5.91) : rain;
            a.albedo=float3(.078,.132,.039)*(.68+.55*cover);
        } else {
            a.albedo=float3(.235,.167,.109)*wear;
            a.emission=a.albedo*honey*(.05+.49*night);
        }
        return a;
    }
    // Portland ashlar, hand-tooled joints, warm hotel windows and roof pool.
    if(m>=161) {
        float2 dv=p.xy-float2(-393.13596,399.55369);
        float2 loc=float2(dot(dv,float2(.25577749,.96673568)),dot(dv,float2(-.96673568,.25577749)));
        float2 uv=abs(n.z)>.95?loc:float2(abs(dot(n.xy,float2(.25577749,.96673568)))>.71?loc.y:loc.x,p.z);
        float grit=noise(uv*53.)-.5;
        float streak=noise(uv*float2(5.83,.096));
        float salt=noise(uv*1.5);
        float wear=.926+.109*salt+.081*streak+.132*grit*fine;
        float3 warm=float3(1.,.649,.322);
        float3 darkMetal=float3(.028,.024,.019);
        if(m<=163) {
            float course=uv.y/(p.z<9.12?.546:.463);
            float lap=uv.x/1.445+.5*fmod(floor(course),2.);
            float joints=max(gridLine(course,.018,fp*.83),gridLine(lap,.006,fp*.41));
            float stain=.171*exp(-.89*max(0.,p.z-.44))+.185*exp(-abs(p.z-9.762)*1.1)+.151*exp(-abs(p.z-13.826));
            float3 base=m==161?float3(.647,.596,.504):m==162?float3(.742,.684,.578):float3(.455,.414,.356);
            float stone=m==161?(.957+.086*hash(float2(lap,course),194))*(1.-.334*joints):.988;
            a.albedo=base*wear*stone*(1.-stain*(.55+streak));
            float amp=.034+.091*exp(-.81*abs(p.z-4.1))+.146*exp(-1.16*abs(p.z-14.2));
            amp+=.054*exp(-4.11*abs(abs(loc.y)-1.86))+.12*exp(-.6*abs(p.z-27.4));
            float dim = id==1901 ? mix(.82,.158,smoothstep(.35,2.46,loc.x)) : .786;
            a.emission=a.albedo*float3(1.,.842,.621)*l.dusk*amp*dim;
            a.glass=.008;
        } else if (m==164 || m==165) {
            float view=max(.22,abs(dot(n,d)));
            float2 inner=uv+float2(dot(d.xy,float2(-n.y,n.x)),d.z)*(m==164?2.46:1.47)/view;
            float seed=hash(float2((uv.x+1.75)/3.504,(uv.y-13.56)/3.86),187);
            float2 room=fract(inner/float2(3.71,4.217));
            float edge=abs(2.*room.x-1.);
            float shade=.19+.57*smoothstep(.38,.49,room.y)+.093*salt;
            float ceiling=step(.968,room.y);
            float bulb=(1.-smoothstep(.017,.16,length(room-float2(.5,.663))));
            float curtain=.6+.37*abs(sin(inner.x*15.));
            float panel=step(.84,edge)*curtain;
            float lit=m==164?.291+.277*seed:mix(.071,.53,step(.425,seed));
            if(id==1901)lit=abs(loc.y)<1.5?.089:.243;
            a.albedo=mix(float3(.034,.063,.073),float3(.156,.129,.101),panel*.571)*wear;
            a.glass=id==1901?.042:m==164?.099:.164;
            a.emission=mix(warm,float3(.87,.825,.731),seed*.23)*(.05+l.dusk*.69)*lit
                *(.56*shade+.54*panel+bulb*1.18+.23*ceiling);
        } else if (m==166) {
            a.albedo=float3(.299,.17,.061)*wear;
            a.emission=warm*(.056+.23*l.dusk);
            a.glass=.253;
        } else if (m==167) {
            a.albedo=float3(.008,.128,.145)*(.69+.451*noise(loc*4.71)+.12*sin(3.5*loc.x+sin(5.*loc.y)));
            a.emission=float3(.018,.203,.217)*(.19+.77*l.dusk);
            a.glass=.335;
        } else if(m==168) {
            a.albedo=float3(.082,.023,.013)*wear;
            a.glass=.079;
        } else if(m==169) {
            a.albedo=float3(.022,.074,.069)*wear;
            a.glass=.158;
        } else {
            a.albedo=darkMetal*wear;
            a.glass=.108;
        }
        return a;
    }
    // No 1 Poultry. Continuous coursing across the splayed cheeks, drum
    // and arcade piers. Individual pieces are split at staggered perpends.
    if(m>=146) {
        float2 diff=p.xy-float2(-387.36,380.78);
        float2 along=float2(-.998216,-.0596934);
        float2 site=float2(dot(diff,along),dot(diff,float2(-along.y,along.x)));
        float level=(p.z-.226)/.772;
        float2 uv=abs(n.z)>.93?site:float2(dot(site,float2(-dot(n.xy,float2(-along.y,along.x)),dot(n.xy,along))),p.z);
        float3 lamp=float3(1.,.661,.368);
        float grit=noise(uv*41.);
        float weather=layers(tex*1.53);
        float drip=noise(uv*float2(4.1,.134));
        float wear=.84+.22*weather+.075*drip+.17*(grit-.5)*fine;
        if (m==146 || m==147 || m==148 || m==158) {
            float x=uv.x;
            if(id==1880 && p.z>19.48 && length(site-float2(3.092,0.))<3.51)
                x=3.29*atan2(site.y,3.092-site.x);
            float2 block=float2((x+.91*floor(level))/1.846,level);
            float joint=max(gridLine(level,.021,fp*.68),gridLine(block.x,.0051,fp*.33));
            float salt=hash(block,42);
            float3 buff=float3(.613,.477,.362), red=float3(.442,.259,.228);
            float3 stone=m==148?float3(.205,.212,.199):m==158?float3(.357,.122,.052):m==147?buff:mix(red,buff,step(.5,fract(.5*level)));
            float rim=abs(n.z)>.92?0.:joint;
            float sill=min(abs(p.z-10.158),abs(p.z-23.73));
            float patina=(.16+.29*drip)*exp(-sill*1.22)+.43*exp(-1.56*max(0.,p.z-.22));
            if(m==148)stone*=1.231;
            a.albedo=stone*wear*(.874+.195*salt)*(1.-.63*rim)*(1.-patina);
            a.glass=m==148?.016:.008;
            float front=1.-smoothstep(5.,21.,site.x);
            float pool=.11+.7*exp(-abs(p.z-1.95)*.568)+.36*exp(-abs(p.z-11.)*.384);
            float glow=.055+.106*front+.27*pool*(.43+.57*pow(abs(cos(uv.x*.716)),3.));
            a.emission=a.albedo*float3(1.,.783,.632)*l.dusk*glow*(.6+.35*max(n.z,0.)+.4*drip);
        } else if (m==150 || m==151 || m==159) {
            // Actual projecting bays, bronze caps and opening lights
            // surround this second, parallax-shifted layer of office bays.
            float view=max(.13,abs(dot(d,n)));
            float2 deep=st+float2(dot(d.xy,float2(-n.y,n.x)),d.z)*(m==151?2.31:1.38)/view;
            float2 room=deep/float2(4.53,3.736);
            float on=hash(room,465);
            float screen=noise(float2(deep.x*7.,.24*deep.y));
            float interior=.23+.22*screen+.38*step(.48,on)+.3*step(.84,fract(room.y));
            float blinds=1.-.29*gridLine(deep.y*6.43,.16,fp*4.2)*fine;
            float beam=gridLine(deep.x*.61,.016,fp*.37);
            float3 tint=m==150?float3(.045,.167,.184):m==151?float3(.039,.075,.079):float3(.055,.086,.096);
            a.albedo=tint*(.66+.45*weather)*(.59+.64*interior);
            a.glass=m==150?.381:m==151?.182:.223;
            float bright=m==151?.721:step(.542,on);
            if (id==1880) bright=m==150?.43:.34;
            a.emission=mix(float3(.096,.367,.416),mix(lamp,float3(.71,.853,1.),step(.75,on)),bright)
                *mix(.015+.078*l.dusk,.049+.423*l.dusk,bright)*interior*blinds*(1.-.816*beam);
        } else if (m==152 || m==160) {
            a.albedo=(m==152?float3(.039,.064,.059):float3(.54,.274,.084))*wear;
            a.glass=m==152?.193:.291;
            a.emission=a.albedo*lamp*l.dusk*.16;
        } else if (m==153 || m==154) {
            float3 tone=m==153?float3(.008,.132,.231):float3(.896,.023,.009);
            if(m==153){
                float2 r=float2(site.y,p.z-22.41);
                float theta=atan2(r.x,r.y);
                tone*=.63+.31*pow(abs(cos(theta*2.-.78)),2.)+.22*smoothstep(1.07,1.44,length(r));
                tone+=float3(.001,.042,.089)*max(0.,r.y);
            }
            a.albedo=tone*wear;
            a.emission=tone*(.13+l.dusk*(m==153?.33:.586));
            a.glass=.075;
        } else if (m==155 || m==156) {
            float line=max(gridLine(st.x*4.,.027,2.*fp),gridLine(st.y*4.,.027,2.*fp));
            a.albedo=(m==155?float3(.028,.112,.312):float3(.868,.538,.049))*wear*(1.-.51*line);
            a.glass=.133;
            a.emission=a.albedo*.153*l.dusk;
        } else {
            a.albedo=(m==149?float3(.035,.101,.064):float3(.108,.22,.061))*wear*(.49+.641*weather);
            a.glass=.024;
        }
        return a;
    }
    // Mansion House. Its north-facing portico has strongly shadowed returns
    // and washed grey ashlar. Sash glazing sits behind the physical astragals.
    bool mansion = id>=1800 && id<=1806;
    float2 houseDelta = p.xy-float2(-335.35,368.06);
    float2 hn = float2(-.33451,-.94239);
    float2 mh = float2(dot(houseDelta,hn),dot(houseDelta,float2(-hn.y,hn.x)));
    if(m==142 || m==143 || m==145) {
        float side = dot(d.xy,float2(-n.y,n.x))/max(.2,abs(dot(n,d)));
        float inside = s+.75*side;
        float lace = noise(float2(inside*12.,p.z*.67));
        float shade = .67+.26*cos((inside+4.2)*4.13)+.16*lace;
        a.albedo=m==145 ? float3(.109,.052,.027)*(.76+.36*noise(st*float2(21.,.6))) :
            (m==142?float3(.018,.048,.081):float3(.037,.061,.073))*(.67+.31*shade);
        a.glass=m==142?.127:m==143?.381:.069;
        float lit = .47+.42*hash(float2(floor(s/3.16),floor(p.z/5.)),560);
        if (m==143) a.emission=float3(.71,.396,.163)*(.035+.77*l.dusk)*lit*shade;
        if (m==142) a.emission=float3(.018,.043,.062)*l.dusk;
        return a;
    }
    if(m==140){
        float u=(-q.y-.055)/2.75;
        float v=(30.16-.41*u+.136*sin(7.*u)-p.z)/1.38;
        float2 r=abs(float2(u,v)-.5);
        float diag=abs(r.x-r.y);
        a.albedo=float3(.014,.032,.115);
        if(diag<.116)a.albedo=float3(.84);
        if(diag<.044)a.albedo=float3(.624,.014,.025);
        if(r.x<.084 || r.y<.167)a.albedo=float3(.88);
        if(r.x<.05 || r.y<.104)a.albedo=float3(.674,.012,.028);
        return a;
    }
    if(m<=113) {
        // Align the local slab courses and repair cuts with Howland Street.
        bool towerBlock = p.x > -3900. && p.x < -3580. && p.y > 1198. && p.y < 1381.;
        if (towerBlock) {
            float2 delta = p.xy-float2(-3698.32,1276.63);
            q = float2(dot(delta,float2(.830,.558)),dot(delta,float2(-.558,.830)));
        }
        // Project into the three straight runs of the Strand. Stone joints
        // run with the kerb. Road repairs share the same surveyed direction.
        bool strandBlock = p.x > -2810. && p.x < -2516. &&
            abs(p.y - (p.x+2643.)*.713 - 4.) < 24.;
        if (strandBlock) {
            float2 axis = p.x < -2697. ? float2(.768,.64) :
                          p.x < -2643. ? float2(.818,.576) : float2(.839,.545);
            float2 delta = p.xy - (p.x < -2697. ? float2(-2697.,-34.) : float2(-2643.,4.));
            q = float2(dot(delta,axis) - (p.x < -2697. ? 66. : 0.),dot(delta,float2(-axis.y,axis.x)));
        }
        bool aligned = id >= 61000u && id <= 61360u;
        if (aligned) {
            float angle = float(id-61000u)*.00872664626;
            float2 axis = float2(cos(angle),sin(angle));
            q=float2(dot(p.xy,axis),dot(p.xy,float2(-axis.y,axis.x)));
        }
        float patch=layers(q*.29), grain=noise(q*41.);
        float wear=noise(q*5.3)*.16 + (grain-.5)*.29*fine;
        float track=pow(abs(cos((q.y+.23*q.x+.23*noise(q*.26))*1.94)),6.);
        bool west=p.x < -808. && p.y > 255. && p.y < 609.;
        float puddle=west?smoothstep(.602,.79,patch+wear*.19):smoothstep(.37,.66,patch+wear*.28);
        a.albedo = float3(.075,.077,.083)*(.66 + .53*patch + wear - .105*track);
        a.glass=.021+.011*track+(.016+.185*l.dusk)*puddle;
        if (m==104 && id==59200u) {
            float2 v=p.xy-float2(-3893.55,-902.3);
            float d=abs(dot(v,float2(-.5503,.83499)));
            float wearBand=.88+.115*cos(d*3.65)*smoothstep(59.,112.,length(v));
            a.albedo=float3(.259,.074,.048)*wearBand*(.76+.42*patch+.22*(grain-.5)*fine);
            a.glass=.024+.064*puddle;
        }
        if(west && m==104) {
            a.albedo *= 1.20 + .36 * fine * (grain-.5);
            a.glass = .012+.006*track+(.084+.061*l.dusk)*puddle;
        }
        if (m==104 && fp<.23) {
            float w=max(.001,fp);
            // Saw cuts, bitumen seals and weathered patches. Leave the
            // ceremonial red surface intact. A subpixel seal fades to grey.
            if (id!=59200u) {
                float2 span=float2(aligned || strandBlock || towerBlock ? 8.8 : 4.31, 3.27);
                // Stagger adjacent reinstatements and soften tar edges.
                float2 g=q/span;
                g.x+=hash(float2(0.,floor(g.y)),40);
                float2 cell=floor(g);
                float pick=hash(cell,41);
                float2 u=(fract(g)-.5)*span;
                float2 offset=float2(.48,.57)*(float2(hash(cell,42),hash(cell,46))-.5);
                float2 edge=abs(u-offset)-float2(span.x*(.21+.19*hash(cell,43)),.24+.93*hash(cell,47));
                float sd=max(edge.x,edge.y)+.046*(noise(q*3.17)-.5);
                float fill=1.-smoothstep(-w,w,sd);
                float seal=(1.-smoothstep(.019,.019+w,abs(sd)))*min(1.,.038/w);
                float mark=(1.-smoothstep(.055,.23,w))*step(.814,pick);
                a.albedo*=1.+mark*(fill*(pick>.95?.107:-.138)-.29*seal);
                if(w<.032) {
                    float cut=abs(noise(q*.89)+.31*(noise(q*5.6)-.5)-.5);
                    float fissure=(1.-smoothstep(.006,.006+w,cut))*min(1.,.006/w);
                    a.albedo*=1.-.421*(1.-smoothstep(.008,.032,w))*fissure*smoothstep(.53,.68,patch);
                }
            }
            a.albedo *= 1.+fine*(.178*(noise(p.xy*21.)-.5)+.136*(grain-.5));
        }
        if (p.x>=-740. && m==104) {
            // Dry aggregate dominates. Trace reflections only in damp patches.
            a.glass = .009 + (.053+.091*l.dusk)*smoothstep(.566,.718,patch+wear*.16);
        }
        if (p.x < -1912. && m==104) {
            float repair=smoothstep(.61,.655,noise(floor(p.xy*float2(.67,.38))*.117));
            a.albedo*=.891+.172*repair+.081*noise(p.xy*2.12);
        }
        if (towerBlock && m==104) {
            float dark = smoothstep(.56,.753,patch+wear*.211);
            a.albedo *= 1.23-.259*dark+.162*fine*(grain-.5);
            a.emission = a.albedo*l.dusk*float3(.067,.071,.088);
            a.glass = .011 + (.041+.105*l.dusk)*dark;
        }
        if (strandBlock && m==104) {
            // Two worn wheel paths on each carriageway, darker at the gullies.
            float across = abs(q.y) + .13*(noise(q*.63)-.5);
            float wearBand = 1.-smoothstep(.11,.56,abs(abs(across-2.63)-.81));
            float edge = smoothstep(4.1,5.33,across);
            float wet = smoothstep(.56,.724,patch + wear*.21 + edge*.117);
            a.albedo *= (1.17 + fine*.32*(grain-.5))*(1.-.127*wearBand-.24*edge-.094*wet);
            a.glass=.009+.003*wearBand+wet*(.054+.095*l.dusk);
            a.emission=a.albedo*float3(.087,.087,.115)*l.dusk;
        }
        if (m==104 && id==65518) {
            a.albedo *= .651+.13*noise(p.xy*7.);
            a.glass *= .763;
        }
        if (m==112) a.albedo*=float3(.68,.70,.75);
        if (m==105 || m==106 || m==111 || m==113) {
            float2 size=m==105?float2(.907,.598):m==111?float2(.238,.138):float2(.846,.292);
            float2 cell=q/size;
            cell.x+=.5*floor(cell.y);
            float joint=max(gridLine(cell.x,.005/size.x,.48*fp/size.x),gridLine(cell.y,.005/size.y,.48*fp/size.y));
            float slab=hash(cell,13);
            float3 base=m==105 ? float3(.364,.34,.302) : m==106 ? float3(.368,.367,.348) : float3(.147,.145,.136);
            if (m==113)base=float3(.109,.113,.121);
            float w=.59+.249*slab+.224*patch+.072*noise(q*12.)+wear*.56;
            a.albedo=base*w*(1.-joint*.59);
            a.glass=(.036+(.051+.16*l.dusk)*puddle)*(.61+.39*slab)*(1.-.94*joint);
            if(fp<.18) {
                // Use the same local joints as the paving above. Dirt
                // collects in the arris, newer stones catch more light.
                float2 u=(fract(cell)-.5)*size;
                float2 margin=.5*size-abs(u);
                float inset=min(margin.x,margin.y);
                float fade=1.-smoothstep(.018,.078,fp);
                float tone=1.+.18*(step(.894,slab)-.106)*(1.-smoothstep(.06,.18,fp));
                if (fade>0.) {
                    tone*=1.-.27*fade*(1.-smoothstep(0.,.046,inset))*(.4+noise(q*9.));
                    if(m==105) tone*=1.+.24*fade*(noise(u*float2(4.,17.)+slab*61.)-.5);
                }
                a.albedo*=tone;
                if(m==105 && slab>.993) {
                    float r=length(u);
                    float w0=max(.001,fp);
                    float cover=(1.-smoothstep(.166-w0,.166+w0,r))*(1.-smoothstep(.05,.18,fp));
                    float rim=1.-smoothstep(.005,.005+w0,abs(r-.143));
                    float grip=(1.-smoothstep(.004,.019,fp))*cos(u.x*167.)*cos(u.y*167.);
                    a.albedo=mix(a.albedo,float3(.057,.061,.067)*(1.+.49*grip+.7*rim),cover);
                }
            }
        }
        if (p.x < -1912. && m==106) {
            float soot=noise(p.xy*float2(3.11,2.3));
            a.albedo*=.711+.262*soot+.137*grain;
        }
        if ((towerBlock || strandBlock) && (m==105 || m==106 || m==111 || m==113)) {
            a.glass *= .279+.257*smoothstep(.55,.7,patch);
            a.emission = a.albedo*l.dusk*float3(.036,.039,.054);
        }
        if (id==2060) {
            a.glass*=m==104?.613:.39;
            if(m!=104)a.albedo*=float3(.76,.81,.87);
        }
        if (p.x < -740. && (m==104 || m==105 || m==106 || m==111 || m==113)) {
            // Wet aggregate collects in low spots, dull stone between. Skip
            // tracing a second city ray where the reflection is imperceptible.
            float pool=smoothstep(.521,.714,patch+.131*wear+.061*noise(q*1.94));
            if(m==104) {
                a.glass = (.007+.005*track)+pool*(.036+.098*l.dusk);
                if(id==59200u) a.glass*=.58;
                a.albedo*=1.05-.16*pool;
            } else {
                a.glass *= .105+.54*pool;
                if(m==113) a.glass += .028*pool;
            }
        }
        if (m==107 || m==108){
            float paint=smoothstep(.286,.474,.39*patch+.33*noise(p.xy*8.)+.28*grain);
            paint *= 1.-fine*.68*smoothstep(.71,.91,noise(p.xy*55.));
            a.albedo=mix(a.albedo,m==107?float3(.736,.714,.634):float3(.755,.487,.06),.38+.59*paint);
            if (m==108 && id==65520) a.albedo=mix(float3(.086),float3(.613,.047,.041),.38+.59*paint);
            a.glass*=.55;
        }
        if (m==109){
            float blister=1.-smoothstep(.015,.022,length(fract(q/.066)-.5)*.066);
            a.albedo=float3(.389,.31,.212)*(.68+.35*patch+fine*.42*blister);
            if (id==60624u) a.albedo*=float3(.91,.324,.333);
            a.glass=.036;
        }
        if (m==110) {
            float diamonds=gridLine((p.x+p.y)*17.,.118,fp*8.)*gridLine((p.x-p.y)*17.,.282,fp*8.);
            a.albedo=float3(.04,.044,.047)*(.65+1.1*diamonds+.27*grain);a.glass=.135;
        }
        return a;
    }
    if(m==114 || m==115 || m==116 || m==138 || m==139 || m==144) {
        float2 block=st*(m==139?float2(4.32,12.45):float2(.82,1.814));
        block.x+=.5*floor(block.y);
        float joint=max(gridLine(block.x,.004,fp*.51),gridLine(block.y,.009,fp*.907));
        float stone=hash(block,21);
        float patina=layers(tex*.87);
        float run=noise(float2(p.x+p.y,p.z*.08)*3.42);
        float factor=.814+.129*stone+.138*patina+.054*(run-.5)+.068*fine*(noise(st*43.)-.5);
        // Rain washes down the shafts. Soot remains tucked beneath the cornices.
        float lip = min(abs(p.z-14.35),min(abs(p.z-16.61),abs(p.z-17.42)));
        float soot = exp(-lip*4.1)*(.14+.26*run);
        if(id==1610 && q.x<1.) {
            factor*=1.-soot;
            if(p.z>17.96 && q.x< -9.5 && m==138)factor*=.57;
            if(m==116)factor*=.86+.082*run;
        }
        factor*=.867+.086*patina;
        float damp=exp(-.83*max(.0,p.z-.3))*(.37+.224*run);
        if(m==114 || m==139)factor*=1.-.347*joint;
        if(m==116)factor*=.924+.10*run;
        float3 base=m==139?float3(.249,.142,.09):m==138?float3(.315,.284,.226):m==114?float3(.556,.514,.447):float3(.687,.659,.595);
        a.albedo=base*factor*(1.-damp);
        float front=step(-17.,q.x)*step(q.x,1.)*step(abs(q.y),19.);
        float wash=.052+.193*front+.13*smoothstep(20.,33.,p.z);
        float swing=.63+.37*pow(abs(cos(q.y*.819)),4.);
        float foot=.23+.77*smoothstep(.2,3.6,p.z);
        float flood=(wash*swing*foot+.042)*(.48+.49*abs(n.x)+.22*n.z);
        if (front>0. && q.x < -5.) flood+=.122*exp(-abs(p.z-15.)*.218);
        a.emission=a.albedo*float3(1.,.689,.395)*flood*l.dusk;
        if (mansion) {
            float dirt = .53*exp(-abs(p.z-17.61)*2.49)+.34*exp(-abs(p.z-4.333)*6.2);
            dirt += .33*exp(-abs(p.z-10.34)*4.1)+.21*exp(-abs(p.z-15.04)*6.2);
            float wear = layers(float2(st.x*.93,p.z*.23));
            if(m==144) a.albedo = float3(.324,.312,.292)*factor*(1.-.18*joint);
            if(m==138) a.albedo*=p.z<3.72?.29:.64;
            if(m==116) a.albedo*=1.154;
            a.albedo*=mix(float3(1.17,1.112,1.024),float3(1.),l.dusk);
            if(id==1802) a.albedo*=.71+.31*max(0.,dot(n,normalize(float3(.28,.61,.88))));
            a.albedo*=float3(.942,.979,1.)*(.814+.212*wear)*(1.-dirt*(.42+.62*run));
            float col = pow(abs(cos(3.14159*mh.y/3.16)),5.);
            float rise = exp(-.117*abs(p.z-6.8));
            float top = exp(-.244*abs(p.z-19.22));
            float wash = (.024+.129*top+rise*(.083+.253*col))*(.42+.58*abs(dot(n.xy,hn)));
            wash *= smoothstep(.5,4.4,p.z)*.739+.261;
            if (mh.x > 2.32 && abs(mh.y)<9.3) wash*=.31;
            if (id==1802) wash*=.83;
            a.emission = a.albedo*float3(1.,.697,.412)*wash*l.dusk;
        }
        return a;
    }
    if (m==117) { a.albedo=float3(.024,.020,.017); a.emission=l.dusk*float3(.112,.061,.023)*(.31+.44*noise(st)); }
    if (m==118 || m==119 || m==122 || m==124 || m==135) {
        float ox=layers(tex*1.37);
        float3 bronze=mix(float3(.039,.032,.019),float3(.061,.128,.114),smoothstep(.33,.66,ox));
        a.albedo=m==118?bronze:m==119?float3(.71,.401,.094):m==122?float3(.085,.106,.126):m==135?float3(.265,.253,.223):float3(.012,.016,.022);
        a.glass=m==118?.104:m==119?.371:m==124?.127:.191;
        if (m==122 && mansion) {
            // Dry staggered slate courses stay distinct from the glazed lantern.
            float2 tile = float2(mh.y*2.95, mh.x*4.07);
            tile.x+=.5*floor(tile.y);
            float seam=max(gridLine(tile.x,.016,fp*1.5), gridLine(tile.y,.052,fp*2.04));
            a.albedo=float3(.078,.084,.089)*(.8+.32*hash(tile,43))*(1.-.39*seam);
            a.glass=.017;
        }
        a.emission=a.albedo*l.dusk*(m==119?.35:.096);
    }
    if(m==120 || m==121 || m==131) {
        float bars=m==120?max(gridLine(s*1.54,.019,fp*.73),gridLine(p.z*.914,.022,fp*.562)):0.;
        float side=dot(d.xy,float2(-n.y,n.x))/max(.15,abs(dot(d,n)));
        float back=s+side*.86;
        float lit=hash(float2(s*.235,p.z*.24),id);
        float lum=step(.25,lit)*(.23+.54*lit)*(.15+.85*l.dusk);
        float blinds=gridLine(back*1.5,.065,fp*.48);
        a.albedo=float3(.026,.05,.066)*(.84+.57*lit)*(1.-.66*bars);
        a.glass=(m==131?.317:.429)*(1.-.84*bars);
        if (m==120) a.emission=float3(.599,.339,.16)*lum*(1.-.83*bars)*(.54+.24*blinds);
        if (m==121) a.emission=float3(.198,.157,.116)*l.dusk;
        if (m==131) {
            float level=p.z-(id>211 ? 2.4 : .093);float strip=slot(level,2.01,.044,fp)+slot(level,3.91,.038,fp);
            a.emission=float3(.272,.228,.151)*l.dusk*(.043+.17*strip);
        }
    }
    if(m==123 || m==128 || m==136 || m==137) {
        a.albedo=m==136?float3(.012,.013,.016):float3(.787,.753,.68);
        a.emission=m==123?float3(4.44,2.93,1.53)*l.dusk:m==128?float3(.86,.644,.4)*l.dusk:m==137?float3(.84,.673,.426)*(.6+1.7*l.dusk):float3(0);
    }
    if(m>=125 && m<=127) {
        float3 lens=m==125?float3(1.,.012,.006):m==126?float3(.012,.85,.486):float3(1.,.341,.046);
        a.albedo=lens*.53;a.emission=lens*(.95+2.38*l.dusk);a.glass=.084;
    }
    if(m==124 && id==60626u && p.z<2.47 && p.z>.44) {
        float band=gridLine((p.z-.665)/.546,.23,fp/.546);
        a.albedo=mix(a.albedo,float3(.708,.687,.625),band);
    }
    if(m==141){a.albedo=float3(.056,.103,.037)*(.56+.90*noise(tex*6.));a.glass=.023;}
    if(m==129){a.albedo=float3(.675,.012,.017);a.glass=.121;}
    if(m==130){a.albedo=float3(.017,.016,.018);a.glass=.025;}
    if(m==132){a.albedo=float3(.775,.77,.699);a.glass=.091;}
    if(m==133){a.albedo=float3(.018,.053,.104);}
    if(m==134){a.albedo=float3(.141,.144,.148);a.glass=.26;}
    return a;
}

// One Blackfriars, its plaza and the retained concrete frame of King's Reach.
// The outer pane picks up the skyline. Behind it warmer winter gardens give
// way to silver fins at the shoulder, and an unoccupied glass hood at the top.
inline Finish southGlass(Face face, float3 p, float3 n, float3 d, int m, uint id, float fp, thread const Day &l) {
    bool vase = id==31341u, hotel = id==32906u;
    bool kings = id==51699u;
    float2 local = p.xy + (vase ? float2(1413.644,231.962) : kings ? float2(1576.64,255.11) : float2(1427.,264.));
    float2 axis=normalize(float2(-n.y,n.x)+float2(.000001,0));
    float facing=max(.17,abs(dot(d,n)));
    float2 slope=float2(dot(d.xy,axis),d.z)/facing;
    float along=dot(local,axis);
    if(id==31344u && m==222) {
        // Fritted lozenges on the rounded return. Horizontal position is
        // constant down each facet, so the joint stays put at grazing angles.
        float h = (p.z-6.66)/2.206;
        float u = along/1.364;
        float w = fp/facing;
        float joint = max(gridLine(h+u,.009,w),gridLine(h-u,.009,w));
        float glaze=.058*noise(local*.411+p.z*.131);
        float3 clay=float3(.817,.811,.782)*(.944+glaze-.46*joint);
        return Finish{clay,clay*.045*l.dusk,.064,.388};
    }
    float warmth=1.-smoothstep(4.,91.,p.z);
    float3 alloy=mix(float3(.466,.563,.596),float3(.413,.235,.134),warmth);
    if(vase && m==207) {
        float2 uv=float2(atan2(local.x,local.y)*13.369,p.z);
        float seam=gridLine(uv.x,.025,fp*.84);
        float3 top = mix(float3(.189,.274,.314),float3(.461,.511,.536),abs(n.z));
        return Finish{top*(1.-.523*seam),top*.04*l.dusk,.473,.162};
    }
    bool ground = m==201;
    float level0 = vase ? 8.08 : kings ? 5.147 : 4.728;
    float pitch = vase ? 3.22383 : (kings ? (p.z>108.213 ? 3.549 : 3.55417) : 3.301);
    float width = vase ? 1.267 : kings ? 1.518 : 1.847;
    float2 panel=float2(ground ? 1.866 : width,ground ? level0 : pitch);
    // Use azimuth for the continuous double skin around the leaning corners.
    if(vase) along=atan2(local.y*.72,local.x)*19.36;
    float2 uv=float2(along,ground ? p.z : p.z-level0)/panel;
    float2 secondaryUV=uv+(vase?.379:.114)*slope/panel;
    Suite inside=rooms(secondaryUV,slope,panel,fp,id,kings && p.z<35.,ground,l);
    float panelID=hash(float2(floor(uv.x),floor(uv.y)),id);
    float floorEdge=slot(fract(uv.y),.137,.076,fp/panel.y);
    float shade=saturate(.57+.372*panelID+.079*inside.blinds);
    float3 pigment=kings ? float3(.038,.066,.069) : hotel ? float3(.044,.085,.104) : float3(.057,.094,.128);
    float3 glass=pigment*(.804+.431*shade)+inside.daylight*(ground?.74:.483);
    float3 emitted=inside.radiance*(ground?.109:.03)+inside.radiance*l.dusk*(vase?.99:1.156);
    float reflectance=ground?.215:(vase?.496:kings?.286:.354);
    if(vase && !ground) {
        float ribs=slot(fract(secondaryUV.x),.46,.067,fp/width);
        float screen=saturate((m==188 ? .85 : .029)+ribs*(.38+.513*panelID)+.68*floorEdge);
        glass=mix(glass,alloy*(.741+.229*shade),screen*.879);
        glass+=float3(.044,.049,.053)*smoothstep(37.,103.,p.z);
        reflectance-=.107*screen;
        emitted*=1.-screen*.921;
    } else if(!ground) {
        glass=mix(glass,pigment*.56,.68*floorEdge);
        emitted*=1.-.925*floorEdge;
    } else {
        float strip=slot(fract(secondaryUV.y),.792,.018,fp*.208);
        emitted += float3(1.,.692,.357)*(.046+.219*l.dusk)*strip;
    }
    return Finish{glass,emitted,reflectance-.064*inside.blinds,.128};
}
