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
inline Finish frontage(float3 p, float3 n, float3 d, int m, uint id, float x, float fp, thread const Day &l) {
    Finish a = {float3(.22), float3(0), 0., .18};
    float seed = rand(id), shift = rand(id + 226);
    bool brick = m == 30 || (m == 33 && seed > .67);
    bool classic = brick || m == 31 || m == 32;
    bool horizontal = (m == 34 && seed < .57) || (m == 33 && shift < .45);
    bool base = p.z < 4.6;
    float height = base ? 4.6 : classic ? 3.09 + shift * .71 : 3.42 + shift * .62;
    float width = base ? 2.85 + .68 * seed : classic ? 2.19 + 1.24 * seed : 1.49 + seed * .91;
    float2 cell = float2(x / width, base ? p.z / 4.6 : 1. + (p.z - 4.6) / height);
    float2 f = fract(cell), df = fp / float2(width, height);
    float2 along = float2(dot(d.xy, float2(-n.y, n.x)), d.z);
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
        float2 block = float2(x, p.z) * (brick ? float2(4.57, 13.333) : float2(.843, 1.62));
        block.x += .5 * floor(block.y);
        float joint = max(gridLine(block.x, .026, fp * (brick ? 2.18 : .51)),
                          gridLine(block.y, .049, fp * (brick ? 6.66 : .81)));
        float granular = hash(block, id);
        float mottled = layers(float2(x * .62, p.z * .114));
        float runoff = noise(float2(x * 2.43, p.z * .11));
        float3 aged = wall * (.825 + .263 * mottled + .071 * runoff + (.5 - granular) * (brick ? .33 : .109));
        aged = mix(aged, brick ? float3(.269, .213, .179) : wall * .538, joint * .63);
        wall = mix(wall, aged, 1. - smoothstep(.17, .52, fp));
    }
    float course = gridLine(cell.y - .924, .025, df.y * .55);
    wall = mix(wall, sill, foot * region.x * .935);
    wall *= recess * (1. - .39 * seam - .19 * course) * piers;
    wall += lintel * region.x * (classic ? .062 : .019);
    if (base) {
        float fascia = slot(f.y, .826, .064, df.y);
        wall = mix(wall, mix(float3(.018, .044, .047), float3(.107, .067, .055), shift), fascia * region.x);
    }
    float post = gridLine(g.x - .5, .018, df.x * .52);
    float rail = gridLine(g.y - (classic ? .531 : .685), .013, df.y * .53);
    if (base) {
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
        if (!base) {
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
        if (base) {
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
    if (base && classic && fp<.31) {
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

// Outer residential quads use the same two starting edges on either side
// of their diagonal. The third point is always at the eaves. See homes.py.
__attribute__((noinline)) Finish dwelling(float3 p, float3 n, float3 d, Face face, float fp, thread const Day &l) {
    uint code = uint(face.b.w) - 49204u;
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
    bool entry = front && ground && col == ((code&1u)==0u ? 0. : bays-1.);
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
    float2 q = float2(dx,dz)+slope*(entry ? .23 : .148);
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
    } else {
        float centre = (head+sill)*.5;
        float meeting = slot(q.y,centre,.039,fp);
        float panes = classical || tone<.39 ? 3. : 2.;
        float muntin = gridLine((q.x/(2.*hw)+.5)*panes,.018,fp*panes/(4.*hw));
        float crossbar = classical || (cottage && variety>.62) ? slot(abs(q.y-centre),(head-sill)*.25,.013,fp) : 0.;
        float bars = max(max(meeting,frame),max(muntin,crossbar)*fall);
        glass = 1.-bars;
        float2 cell = (float2(x,p.z)+slope*.148)/float2(pitch,h);
        Suite r = rooms(cell,slope,float2(pitch,h),fp,seed,false,false,l);
        float3 pane = float3(.021,.034,.041) + r.daylight*.55*(1.-.84*l.dusk);
        float curtain = smoothstep(hw*.62,hw*.83,abs(q.x))*step(.45,hash(floor(cell),seed+228u));
        pane += float3(.151,.133,.104)*curtain*(1.-.73*l.dusk)*(.9+.1*sin(q.x*76.)*fine);
        ret.emission = r.radiance*mix(.014,.822,l.dusk)*(1.-.36*curtain);
        inner = mix(pane,timber, bars);
    }
    ret.albedo = mix(wall,mix(recess,inner*shade,back),open);
    ret.glass = glass*open*back*.188;
    ret.emission *= glass*open*back;
    return ret;
}
