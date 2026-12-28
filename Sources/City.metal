#include <metal_stdlib>
#include <metal_raytracing>
using namespace metal;
using namespace raytracing;
typedef primitive_acceleration_structure World;
struct Face {
    float4 a, b, c;
};
struct Camera {
    float4 eye, right, up, forward;
};
struct Frame {
    Camera now, prev;
    float4 options, jitter;
};
struct Day {
    texture2d<float, access::sample> env, relief, lamps;
    float3 sun, beam, fill, sky, horizon;
    float dusk, night;
};
constant float PI = 3.14159265;
inline uint mash(uint x) {
    x ^= x >> 16;
    x *= 0x7feb352du;
    x ^= x >> 15;
    x *= 0x846ca68bu;
    return x ^ (x >> 16);
}
inline float rand(uint x) { return float(mash(x) >> 8) * (1.0 / 16777216.0); }
inline float hash(float2 p, uint seed = 0) {
    int2 j = int2(floor(p));
    return rand(uint(j.x) * 87979u + uint(j.y) * 7297u + seed * 5531u);
}
inline float noise(float2 p) {
    float2 j = floor(p), f = fract(p);
    f = f * f * (3 - 2 * f);
    return mix(mix(hash(j), hash(j + float2(1, 0)), f.x), mix(hash(j + float2(0, 1)), hash(j + 1), f.x), f.y);
}
inline float layers(float2 p) {
    float v = 0, a = .53;
    for (int i = 0; i < 5; i++) {
        v += a * noise(p);
        p = float2(p.x * 1.6 - p.y * 1.24, p.y * 1.6 + p.x * 1.24) + 17.5;
        a *= .49;
    }
    return v;
}
inline Day lighting(float t, texture2d<float, access::sample> env, texture2d<float> relief,
                    texture2d<float> lamps) {
    Day l = {env, relief, lamps};
    l.dusk = saturate(t - 1.0);
    l.night = saturate(t - 2.);
    float noon = saturate(t);
    l.sun = normalize(mix(float3(-.98, -.31, .236), float3(-.46, -.61, .75), noon - l.dusk));
    if (t > 1.)
        l.sun = normalize(float3(-.96, -.14, .14 - .23 * l.dusk));
    l.beam = mix(float3(1.76, 1.23, .74), float3(1.24, 1.16, 1.025), noon - l.dusk) * (1 - l.dusk);
    l.fill = mix(float3(.236, .275, .347), float3(.06, .087, .16), l.dusk);
    l.sky = mix(float3(.105, .25, .50), float3(.014, .024, .071), l.dusk);
    l.horizon = mix(float3(.69, .77, .89), float3(.26, .297, .48), l.dusk);
    l.fill *= 1. - .62 * l.night;
    l.horizon = mix(l.horizon, float3(.051, .062, .104), l.night);
    l.sky = mix(l.sky, float3(.003, .0075, .016), l.night);
    return l;
}
inline float3 atmosphere(float3 d, thread const Day &l, bool clouds) {
    float y = max(.0, d.z), s = dot(d, l.sun), a = 1. - s;
    float3 horizon = l.horizon + float3(.47, .242, .09) * exp(-a * 3.);
    float3 c = mix(horizon, l.sky, 1. - exp(-4.65 * y));
    c += float3(1, .81, .55) *
         (.18 * exp(-6 * a) + .7 * exp(-55 * a) + 4 * exp(-1700 * a) + 11 * exp(-27000 * a)) * (1 - l.dusk);
    if (clouds) {
        constexpr sampler panorama(coord::normalized, s_address::repeat, t_address::clamp_to_edge,
                                   filter::linear);
        float2 st = float2(.596 + atan2(d.x * l.sun.y - d.y * l.sun.x, d.x * l.sun.x + d.y * l.sun.y) / (2. * PI),
                           .50 - asin(clamp(y, 0., 1.)) / PI - .195 * y * (1. - y));
        float3 photo = l.env.sample(panorama, st).rgb;
        photo = pow(max(photo, float3(.005)), float3(1.67)) * float3(1.08, .99, .94);
        float3 exposed = photo * float3(.423, .43, .518);
        c = mix(exposed, c, .20) * (1. - l.dusk) +
            l.dusk * (photo * float3(.075, .093, .157) + float3(.02, .02, .06));
        float s = smoothstep(.0, .24, y);
        c = mix(c, c * float3(.44, .60, .92), s * .82);
        c += float3(1., .8, .45) * 12. * exp(-23000. * a) * (1. - l.dusk);
    }
    if (l.dusk > .5) {
        float3 solar = float3(.174, .049, .024) * exp(-y * 10.) * pow(saturate(dot(d, l.sun)), 3.);
        float3 night = mix(float3(.042, .043, .068), float3(.002, .004, .015), 1. - exp(-y * 7.));
        night += min(c, .34) * float3(.027, .046, .076);
        night += solar * .17;
        c = mix(c * float3(.67, .73, .86) + solar, night, l.night);
    }
    return c;
}
inline float3 haze(float3 rgb, float t, float3 d, thread const Day &l) {
    float amount = 1. - exp(-max(t - 64., 0.) * .000052 - .00036 * max(0., t - 2060.));
    return mix(
        rgb, (l.horizon + float3(.27, .13, .02) * (1. - l.night * .94) * pow(saturate(dot(l.sun, d)), 4.)) * .47,
        amount);
}
inline float gridLine(float a, float width, float fp) {
    float t = abs(fract(a + .5) - .5);
    float s = 1. - smoothstep(width - max(fp, .0002), width + max(fp, .0002), t);
    return mix(s, width * 2, smoothstep(.18, .56, fp));
}
inline bool shade(World world, float3 p, float3 d, float maxDist = 1900.) {
    intersector<triangle_data> r;
    r.assume_geometry_type(geometry_type::triangle);
    r.force_opacity(forced_opacity::opaque);
    r.accept_any_intersection(true);
    return r.intersect(ray(p, d, .015, maxDist), world).type != intersection_type::none;
}
constexpr sampler groundSampler(coord::normalized, address::clamp_to_edge, filter::linear);
inline float2 atlasUV(float2 p) { return .5 + p * float2(1., -1.) / 4800.; }
inline float lanterns(float2 p, thread const Day &l) { return l.lamps.sample(groundSampler, atlasUV(p)).x; }
inline float3 beyond(float3 p, float3 d, thread const Day &l, bool detail) {
    float3 sky = atmosphere(d, l, detail);
    if (d.z > .109)
        return sky;
    float2 border = (select(float2(-1390, -1435), float2(1390, 1445), d.xy >= 0.) - p.xy) /
                    select(d.xy, float2(.0001), abs(d.xy) < .0001);
    bool inside = abs(p.x) < 1390. && p.y > -1435. && p.y < 1445.;
    float start = inside ? max(.1, min(border.x, border.y)) : .1;
    if (d.z > .04 && p.z + start * d.z > 55.)
        return sky;
    float descent = max(.00001, -d.z);
    float near = max(start, (p.z - 55.) / descent);
    float far = min(3900., (p.z + 1.5) / descent);
    float alt = d.z + (p.z - 9.) / 15200.;
    float ridge = (layers(d.xy * 10.) - .5) * .021 + layers(d.xy * 431.) * .004;
    float az = atan2(d.x, d.y);
    float viewDistance = min(21000., max(2., p.z) / descent);
    float2 ground = p.xy + d.xy * viewDistance;
    float2 detailUV = ground * .031;
    float small = hash(detailUV);
    float middle = noise(ground * .011);
    float blocks = layers(ground * .0015);
    float fleck = hash(floor(ground * .08));
    float line = hash(float2(az * 780., 0.)) * .002 + noise(d.xy * 115.) * .002;
    float cloud = smoothstep(-.0035, .005, alt - ridge - line) * .52 + .48 * smoothstep(-.017, .025, alt - ridge);
    float3 fog =
        mix(float3(.41, .456, .507), mix(float3(.019, .031, .061), float3(.016, .019, .035), l.night), l.dusk);
    float3 suburb = float3(.146, .13, .116) * (.32 + middle * .48 + small * .53 + .29 * fleck) * (.42 + blocks);
    float3 lights = float3(.24, .118, .049) * smoothstep(.79, .99, fleck) * (.14 + smoothstep(.52, .72, blocks));
    suburb = mix(suburb, suburb * float3(.056, .085, .16) + lights, l.dusk);
    float distanceWeight = mix(.13, .71, smoothstep(2200., 14500., viewDistance)) + .057 * (blocks - .5);
    distanceWeight = mix(distanceWeight, .973, smoothstep(11900., 20900., viewDistance));
    float3 distant = mix(mix(suburb, fog, distanceWeight), sky, cloud);
    if (near > far || near > 3500. || (d.z >= 0. && p.z + start * d.z > 55.))
        return distant;
    float stepSize = clamp((far - near) / 31., 1.95, 11.);
    float t = near;
    float4 land = 0;
    float3 q = p;
    bool reached = false;
    for (int i = 0; i < 43; i++) {
        q = p + t * d;
        if (any(abs(q.xy) > 2392.) || t > far + stepSize)
            break;
        land = l.relief.sample(groundSampler, atlasUV(q.xy));
        if (q.z < max(.05, land.x * 56. - .55)) {
            reached = true;
            break;
        }
        t += stepSize;
    }
    if (!reached)
        return distant;
    float lo = max(start, t - stepSize);
    for (int i = 0; i < 4; i++) {
        float mid = .5 * (lo + t);
        float3 pt = p + mid * d;
        float4 f = l.relief.sample(groundSampler, atlasUV(pt.xy));
        if (pt.z <= max(.05, f.x * 56. - .55)) {
            t = mid;
            land = f;
        } else
            lo = mid;
    }
    q = p + t * d;
    float left = l.relief.sample(groundSampler, atlasUV(q.xy + float2(1.65, 0.))).x;
    float right = l.relief.sample(groundSampler, atlasUV(q.xy - float2(1.65, 0.))).x;
    float back = l.relief.sample(groundSampler, atlasUV(q.xy + float2(0., 1.65))).x;
    float front = l.relief.sample(groundSampler, atlasUV(q.xy - float2(0., 1.65))).x;
    float3 fn = normalize(float3(right - left, front - back, .057));
    float roof = smoothstep(.51, .85, fn.z);
    float g = hash(floor(q.xy * .041));
    float3 wall = mix(float3(.077, .063, .054), float3(.289, .245, .219), g);
    float row = gridLine(q.z / 3.81, .23, .00021 * t);
    float bay = gridLine(dot(q.xy, float2(.36, .28)), .172, .00029 * t);
    float pane = (1. - row) * (1. - bay);
    float3 colour =
        mix(wall * (1. - pane * .72), mix(float3(.062, .061, .06), float3(.197, .183, .169), land.w), roof);
    if (land.x < .046)
        colour = float3(.058, .058, .057);
    if (land.w < .29)
        colour *= float3(.54, .71, .4);
    colour *= .208 + .44 * land.y + .54 * max(0., dot(l.sun, fn)) * land.y;
    colour *= mix(float3(.69, .79, .99), float3(1.45, 1.17, .89), saturate(1.27 * dot(l.sun, fn) * land.y));
    colour += float3(.013, .019, .027) * (.4 + land.y);
    float lamp = land.z * land.z;
    float3 lamps = float3(.61, .27, .063) * lamp +
                   float3(.33, .234, .148) * pane * (1. - roof) *
                       step(.58, hash(float2(floor(q.z / 3.8), floor(q.x * .13 + q.y * .11))));
    colour = mix(colour, colour * float3(.055, .077, .139) + lamps, l.dusk);
    if (land.x < .005 && land.w > .03) {
        float f = hash(q.xy * float2(.71, 2.41));
        colour = mix(float3(.095, .125, .146), float3(.006, .013, .024), l.dusk) * (.73 + .56 * f);
    }
    float fade = max(smoothstep(1650., 3030., t), smoothstep(1810., 2380., max(abs(q.x), abs(q.y))));
    return mix(haze(colour, t, d, l), distant, fade);
}
struct Finish {
    float3 albedo, emission;
    float glass;
    float rough;
};
inline Finish building(float3 p, float3 n, float3 d, int m, uint id, float fp, thread const Day &l) {
    Finish a = {float3(.25), float3(0), 0., .5};
    float v = rand(id), v2 = rand(id + 2121);
    float x = abs(n.z) < .99 ? dot(p.xy, normalize(float2(-n.y, n.x))) : p.x;
    x += v * 45;
    bool hi = (m == 10 || m == 11 || m == 12 || m == 16 || m == 20 || m == 36);
    if (m >= 62 && m <= 68) {
        float2 v = p.xy - float2(221., -376.8);
        float u = dot(v, float2(.958, -.287));
        float t = dot(v, float2(.287, .958));
        float z = p.z;
        float3 hazeGrey = float3(.334, .402, .432);
        float3 paint =
            mix(float3(.124, .189, .218), hazeGrey, step(.5, noise(float2(u * .046 + z * .057, z * .13))));
        float sheer = clamp((-u - 50.) * .046 + .95, .7, 3.3);
        if (m == 63) {
            float2 cam = float2(u * .106 + z * .247, z * .176 + u * .044);
            float stripe = sin(u * .162 + z * .44) + .47 * sin(u * .379 - z * .47) + .18 * noise(cam * 1.51);
            paint = mix(float3(.047, .085, .11), hazeGrey, smoothstep(-.37, -.24, stripe));
            paint = mix(paint, float3(.158, .254, .277), smoothstep(.71, .85, stripe));
            float salt = smoothstep(-5.25, -3.71, z);
            float hole = length(float2((fract(u / 1.41) - .5) * 1.41, z + 1.14 - .61 * (sheer - 1.)));
            paint *= mix(.185, 1., salt);
            paint *= 1. - .89 * (1. - smoothstep(.132, .17 + fp * .37, hole)) * (1. - smoothstep(.25, .63, fp));
            paint *= 1. - .17 * gridLine(z * .89, .025, fp * .53);
        }
        if (m == 62)
            paint = hazeGrey * (.82 + .28 * hash(floor(float2(u * .51, z * .71))));
        if (m == 64)
            paint = float3(.297, .215, .144) * (1. - .29 * gridLine(t * 4., .056, fp * 2.));
        if (m == 65) {
            float boot = exp(-abs(z + 5.43 + .12 * noise(v)) * 2.);
            paint = mix(float3(.019, .027, .031), float3(.108, .066, .033), boot);
        }
        if (m == 66)
            paint = float3(.587, .621, .614);
        if (m == 67) {
            paint = float3(.012, .032, .04);
            a.glass = .325;
            a.emission = l.dusk * float3(.52, .273, .076);
        }
        if (m == 68)
            paint = float3(.62, .305, .059);
        a.albedo = paint * (.87 + .18 * noise(float2(u * 2, t * 2) + z));
        a.emission += paint * l.dusk * float3(.21, .197, .172) * smoothstep(-4., 2., z);
        return a;
    }
    if (m == 50 || m == 51 || m == 52) {
        float2 q = p.xy - float2(66, 144);
        q = float2(.9864 * q.x - .16425 * q.y, .16425 * q.x + .9864 * q.y);
        float front = smoothstep(.44, .78, abs(dot(n.xy, float2(.16425, .9864))));
        float sunlit = mix(.62, 1., smoothstep(10., 136., p.z));
        if (m == 52) {
            a.albedo = float3(.64, .66, .68) * sunlit;
            a.glass = .083;
            a.emission = l.dusk * float3(.052, .073, .083) * (.68 + .32 * noise(q * .12));
            return a;
        }
        float v = (p.z - 9.54) / 4.01;
        float pane = mix(q.y, q.x, front);
        float u = pane / (1.245 + .13 * saturate(p.z / 140.));
        float floorEdge = gridLine(v, .055, fp * .145);
        float mullion = gridLine(u, .034, fp * .35);
        float r = hash(float2(floor(u / 7.), floor(v)), 303);
        float blind = hash(float2(u, v), 304);
        float slat = gridLine(v * 6., .075, fp * .61) * front;
        if (m == 51) {
            float divider = max(gridLine(q.y * .569, .045, fp * .21), gridLine(q.x * .57, .035, fp * .21));
            a.albedo = mix(float3(.025, .048, .06), float3(.20, .23, .24), divider);
            a.glass = (1. - .8 * divider) * .145;
            a.emission = l.dusk *
                         mix(float3(.085, .17, .145), float3(.8, .452, .135),
                             smoothstep(138., 142., p.z) * (1. - smoothstep(142., 147., p.z))) *
                         (.6 + .45 * blind) * (1. - divider);
            return a;
        }
        float frame = max(mullion, floorEdge);
        float dark = smoothstep(.37, .94, abs(dot(n.xy, float2(.9864, -.16425))));
        float3 cladding = mix(float3(.017, .036, .046), float3(.115, .149, .158), .52 * blind + .35 * r);
        a.albedo = mix(cladding, mix(float3(.085, .115, .132), float3(.47, .50, .54), mullion), frame);
        float curtain = (1. - smoothstep(-.032, .032, fract(v) - (.15 + .67 * r))) * smoothstep(.51, .57, blind);
        a.albedo += slat * .034 + dark * .042 + curtain * float3(.053, .048, .04);
        a.glass = (.174 + .092 * r + .041 * blind) * (1. - frame * .72) * (1. - .35 * slat);
        float floorLight = hash(float2(floor(v), 41.), 303);
        float work = smoothstep(.33, .71, floorLight * .62 + r * .38);
        float luminaire = gridLine(v - .783, .033, fp * .135);
        a.emission = l.dusk * (1. - frame) * (.017 + work * (.054 + .28 * luminaire)) * (.56 + .58 * blind) *
                     mix(float3(.79, .92, 1.), float3(1., .724, .443), smoothstep(.35, .64, r));
        return a;
    }
    if (m >= 53 && m <= 61) {
        float2 q = p.xy - float2(575., -635.);
        float2 uv = float2(.92399 * q.x - .38235 * q.y, .38235 * q.x + .92399 * q.y);
        float wy = min(abs(uv.y - 112.), abs(uv.y - 194.));
        float h = p.z;
        if (m == 53 || m == 54) {
            float course = floor(h * 2.35);
            float block = hash(float2(x * 1.11 + floor(h * 2.35) * .46, course), id);
            float mortar =
                max(gridLine(h * 2.35, .026, fp * .96), gridLine(x * 1.11 + course * .46, .017, fp * .55));
            float wash = layers(float2(x * .3, h * .126));
            float grain = noise(float2(x * 6., h * 6.));
            float wear = .73 + .27 * block + .29 * wash + .105 * grain - .31 * mortar;
            float bottom = smoothstep(-5.7, 2.4, h);
            float tone = m == 54 ? .53 : .349;
            a.albedo = float3(1., .938, .828) * tone * wear * (.44 + .53 * bottom);
            if (id == 902)
                a.albedo *= .66;
            float across = min(abs(uv.x), abs(abs(uv.x) - 10.9));
            float along = min(wy, abs(wy - 6.5));
            float cone = .697 + abs(h - 4.) * .049;
            float offs = abs(dot(n.xy, float2(.92399, -.38235))) > .64 ? along : across;
            float column = exp(-offs * offs / (cone * cone * .58));
            float wallWash = (.042 + .99 * column) * (.11 + .89 * exp(-abs(h - 6.) * .050));
            wallWash += .29 * exp(-abs(h - 42.) * .258) + .126 * exp(-abs(h - 24.) * .416);
            a.emission = a.albedo * float3(1.32, .994, .651) * (id == 902 ? .108 : wallWash) * l.dusk;
            return a;
        }
        if (m == 55) {
            a.albedo = float3(.069, .086, .102) * (.8 + .27 * hash(float2(x * 4., h * 4.)));
            a.glass = .075;
            a.emission = float3(.025, .036, .063) * l.dusk;
        }
        if (m == 56) {
            a.albedo = float3(.018, .029, .035);
            a.glass = .112;
            a.emission =
                l.dusk * float3(.85, .521, .225) * (.042 + .20 * hash(float2(floor(x / 3.), floor(h / 6.))));
            if (wy > 8.8 && h > 36.)
                a.emission = float3(.037, .081, .15) * l.dusk;
        }
        if (m == 57) {
            a.albedo = float3(.84, .435, .05);
            a.glass = .22;
            a.emission = float3(.66, .31, .051) * l.dusk;
        }
        float spot = .26 + .73 * pow(.5 + .5 * cos(uv.y * .423), 2.) + .33 * exp(-abs(h - 39.) * .42);
        if (m == 58) {
            a.albedo = float3(.039, .296, .523);
            a.emission = float3(.018, .095, .182) * l.dusk * spot;
        }
        if (m == 59) {
            a.albedo = float3(.795, .8, .78);
            a.emission = float3(.236, .344, .417) * l.dusk * spot;
        }
        if (m == 60) {
            a.albedo = float3(.58, .015, .019);
            a.emission = float3(.32, .01, .006) * l.dusk;
        }
        if (m == 61) {
            a.albedo = float3(.81, .75, .61);
            a.emission = float3(6.3, 3.69, 1.83) * l.dusk;
        }
        return a;
    }
    if (m == 38) {
        float trim = gridLine(p.z * .143, .072, fp * .08);
        float stone = hash(float2(x * 1.15 + floor(p.z * 2.) * .5, p.z * 2.), id);
        float glass = (1. - gridLine(x / 3., .344, fp * .17)) * (1. - gridLine(p.z / 8., .21, fp * .062));
        a.albedo =
            mix(float3(.344, .305, .25) * (.64 + .34 * stone + .51 * trim), float3(.029, .032, .04), glass);
        return a;
    }
    if (m == 20 && id == 303) {
        float bay = gridLine(x * .47, .026, fp * .24);
        float rail = gridLine(p.z / 3.18, .024, fp * .16);
        float frame = max(bay, rail);
        float column = gridLine(x * .121, .062, fp * .06);
        float3 lobby = mix(float3(.028, .057, .066), float3(.136, .128, .093), column);
        a.albedo = mix(lobby, float3(.17, .175, .174), frame);
        a.glass = .39 * (1. - frame * .85);
        float panel = gridLine(p.z / 7.68, .037, .017 + fp * .15);
        a.emission =
            float3(1., .69, .361) * (.19 + .81 * l.dusk) * (.047 + .135 * column + .36 * panel) * (1. - frame);
        return a;
    }
    if ((m >= 30 && m <= 36) || hi) {
        if (abs(n.z) > .78 && m != 12) {
            a.albedo = float3(.125, .137, .147);
            return a;
        }
        float pitch = hi ? (id == 101 ? 3.53 : 4.06) : (3. + .86 * v);
        if (m == 20)
            pitch = 5.8;
        float width = hi ? (id == 101 ? 1.52 : 1.47) : 1.83 + .95 * v2;
        float2 u = float2(x / width, (p.z - .3) / pitch);
        float2 f = fract(u);
        float fr = fp / width, fl = fp / pitch;
        float r = hash(u, id), r2 = hash(floor(u) / float2(4, 1), id);
        float y = saturate(1. - fp * .28);
        float3 wall = float3(.59, .515, .41);
        if (m == 30)
            wall = mix(float3(.151, .081, .052), float3(.355, .218, .159), v);
        if (m == 31)
            wall = mix(float3(.29, .246, .21), float3(.64, .52, .39), v);
        if (m == 32)
            wall = mix(float3(.38, .34, .285), float3(.79, .706, .57), v);
        if (m == 33)
            wall = float3(.24, .204, .181);
        if (m == 34)
            wall = float3(.46, .456, .423);
        if (m == 35)
            wall = float3(.122, .113, .102);
        float vertical = gridLine(u.x, hi ? .029 : (m == 35 ? .073 : .15), fr * .58);
        float slab = gridLine(u.y, hi ? .037 : .187, fl * .55);
        float frame = max(vertical, slab);
        float3 steel = mix(float3(.065, .084, .094), float3(.56, .585, .61), v);
        float band = gridLine(u.y - .112, .079, fl * .52);
        if (hi) {
            if (m == 36) {
                vertical = max(vertical, gridLine(u.x * .5, .028, fr * .29));
                frame = max(vertical, slab);
                steel = float3(.51, .53, .57);
            }
            if (id == 101) {
                float joint = gridLine(u.x / 3., .021, fr * .21);
                frame = max(frame, joint);
                steel = float3(.05, .064, .085);
                if (p.z > 244.)
                    steel = float3(.56, .63, .68);
            }
            if (m == 16) {
                float az = atan2(p.y - 503.5, p.x - 289.5) * (.5 / PI);
                float px = az * 18, level = p.z / 8.4;
                float rr = max(9., length(p.xy - float2(289.5, 503.5)));
                float fw = fp / rr * 2.3;
                frame = max(gridLine(px - level, .02, fw), gridLine(px + level, .024, fw));
                float strip = smoothstep(.26, .36, fract(az * 6 - p.z / 72.));
                v = mix(.04, .89, strip);
                band = 0;
                steel = float3(.7, .74, .75);
            }
            wall = steel;
        } else {
            float top = gridLine(u.y - .745, .028, fl * .6);
            wall *= 1. - .3 * gridLine(u.y - .32, .048, fl * .7);
            if (m == 30 && fp < .14)
                wall *= 1. - .16 * max(gridLine(p.z * 10, .054, fp * 5),
                                       gridLine(x * 4 + floor(p.z * 10) * .5, .042, fp * 2));
            if (m == 32 || m == 31)
                wall *= 1. + .35 * top - .25 * gridLine(u.y - .83, .043, fl * .55);
            if (p.z < 4.5) {
                frame = max(gridLine(u.x, .06, fr * .5), gridLine(p.z / 4.5, .072, fp * .13));
            }
        }
        // Parallax across recessed blinds and the darker slab behind the curtain wall.
        float depth = 1. / max(.21, abs(dot(d, n)));
        float2 room = f + float2(dot(d.xy, float2(-n.y, n.x)), d.z) * depth * .39;
        float blind = smoothstep(.34, .39, r2) * smoothstep(.64, .69, r);
        float lit = (r2 > .58 && r > .22 && hash(float2(id + 8, floor(u.y)), id) > .19) ? .08 : .002;
        if (m == 20)
            lit = .68;
        float variation = mix(.55, r * .56 + r2 * .44, y);
        float3 pane = mix(float3(.013, .024, .033), float3(.075, .123, .15), variation * .76 + v * .17);
        if (m == 11 || m == 35)
            pane *= .55;
        // Floor plates, blinds and recessed strips inside the panes, moving with parallax.
        float2 recess = fract(room);
        float ceiling = 1. - smoothstep(.018, .049, abs(recess.y - .78));
        float jamb = 1. - smoothstep(.035, .083, abs(recess.x - .115));
        float strip = ceiling * step(.14, recess.x) * step(recess.x, .87) * step(.51, r2);
        pane *= 1. - y * (jamb * .47 + step(.78, recess.y) * .31);
        if (id == 101) {
            pane *= .74;
            pane += float3(.099, .085, .072) * blind * step(.29, f.y);
        }
        if (m == 34 && id == 72)
            wall = float3(.36, .349, .318);
        if (m == 16)
            pane *= .38 + .45 * v;
        pane += y * (.10 * blind + .021 * step(.74, room.y) + .012 * step(.79, room.x)) * float3(1, .9, .73);
        float3 litColor = mix(float3(1, .438, .096), float3(.98, .865, .63), rand(id + uint(p.z / pitch)));
        a.emission = litColor * (1. - frame) * (.28 * mix(.006, lit, y) + strip * y * .095);
        if (l.dusk > .5) {
            float storey = floor(u.y);
            float tenant = hash(float2(floor((storey + v * 7.) / 3.0), 42.), id);
            float supply = hash(float2(storey, 3.), id);
            float wing = hash(float2(floor(u.x / (hi ? 10. : 6.)), floor(storey / 2.)), id);
            float suite = hash(float2(floor(u.x / (hi ? 5. : 3.)), storey), id);
            float occupancy = hi ? tenant * .22 + wing * .273 + suite * .185 + supply * .322
                                 : wing * .21 + suite * .38 + supply * .22 + r * .19;
            float threshold = hi ? .459 : .58;
            float active =
                smoothstep(threshold - .055, threshold + .053, occupancy + .135 * (v - .5) - l.night * .036);
            float2 uvRoom = fract(f + float2(dot(d.xy, float2(-n.y, n.x)), d.z) * depth * .27);
            float partition = gridLine(uvRoom.x, .042, fr * .47);
            float furniture = smoothstep(.23, .34, uvRoom.y + .109 * r);
            float interior = (.52 + .35 * r + .18 * blind) * (.25 + .75 * furniture) * (1. - .69 * partition);
            float fluorescent =
                gridLine(uvRoom.y - .79, .034, .72 * fl) * (1. - gridLine(uvRoom.x, .12, fr * .53));
            float ceilingLamp = hi ? .93 * fluorescent : .18 * fluorescent;
            float shade = hi ? 1. - .66 * band : .75;
            float warm = saturate(hi ? .92 * tenant + .44 * wing - .24 : .63 + .4 * wing);
            float3 cold = float3(.538, .768, 1.);
            float3 amber = float3(1., .545, .216);
            float3 color = mix(cold, amber, smoothstep(.23, .78, warm));
            float block = hash(float2(floor((u.x + 4. * supply) / 4.), floor((storey + 1.) / 2.)), id + 149);
            float rented = hi ? .095 + .94 * smoothstep(.12, .53, block) : 1.;
            float intensity = (hi ? .305 : .242) * active * (.36 + .97 * suite) * (.42 + .78 * supply) * rented;
            float lightLevel = mix(.51, interior + ceilingLamp * 2.16, y);
            if (m == 16)
                lightLevel *= .38 + .64 * v;
            if (m == 20 || p.z < 4.45) {
                color = float3(1., .598, .257);
                lightLevel = interior * .94 + ceilingLamp;
                intensity = .14 + .27 * suite;
            }
            float fireStair = hi ? .037 * step(.93, hash(float2(floor(u.x * .5), 0.), id)) : 0.;
            a.emission = (1. - frame) * shade * color * (.0016 + lightLevel * intensity + fireStair);
            if (id == 101 && p.z > 225.)
                a.emission *= .51;
        }
        if (id == 101 && p.z > 244.) {
            float beacon = exp(-abs(p.z - 246.) * .27);
            a.emission = l.dusk * float3(.57, .77, 1.) * (.012 + .099 * beacon + .077 * frame) * (.48 + .52 * r);
        }
        float glass = hi ? (m == 11 ? .205 : .295) : .245;
        if (m == 16)
            glass = .045 + .236 * v;
        if (id == 101)
            glass = .435 + variation * .105;
        if (m == 12)
            glass = id == 881 ? .155 : .67;
        a.glass = glass * (1 - .88 * frame) * (1. - .39 * band) * (.89 + .19 * variation);
        a.albedo = mix(pane * (1. - .55 * band), wall, frame);
        a.rough = hi ? .055 : .18;
        return a;
    }
    if (m == 1) {
        float2 stone = float2(p.x + .5 * fmod(floor(p.y * 1.51), 2.), p.y * 1.51);
        a.albedo = float3(.342, .326, .303) * (.74 + .25 * hash(stone) + .27 * noise(p.xy * .185));
        if (fp < .65) {
            float seam = max(gridLine(stone.x, .009, fp * .52), gridLine(stone.y, .013, fp * .75));
            float spots = noise(p.xy * 22.);
            a.albedo *= (.78 + .23 * spots + .19 * noise(p.xy * 1.65)) * (1. - .46 * seam);
        }
    }
    if (m == 2)
        a.albedo = float3(.085, .14, .056) * (.54 + .83 * noise(p.xy * .22));
    if (m == 3) {
        float grain = hash(p.xy * 34);
        float patch = layers(p.xy * .35);
        a.albedo = float3(.079, .084, .09) * (.55 + .54 * patch + (.15 + .23 * saturate(1. - fp * 4)) * grain);
    }
    if (m == 4)
        a.albedo = float3(.65, .62, .54);
    if (m == 8)
        a.albedo = float3(.7, .45, .095);
    if (m == 69) {
        float bark = layers(p.xy * 6.37 + p.z * .735);
        a.albedo = mix(float3(.059, .047, .035), float3(.378, .329, .247), smoothstep(.38, .71, bark));
    }
    if (m == 5) {
        float2 canopy = p.xy + float2(.79, -.564) * p.z;
        float leaf = .54 * layers(canopy * 6.44) + .46 * noise(float2(p.y + p.z, p.x - p.z) * 15.6);
        float f = layers(canopy * .68);
        float dapples = mix(.78, smoothstep(.2, .74, leaf), 1. - smoothstep(.068, .42, fp));
        float vlight = (.39 + 1.33 * dapples) * (.69 + .66 * v) * (.88 + .44 * n.z);
        a.albedo = mix(float3(.032, .059, .018), float3(.131, .207, .054), f * f * 1.67) * vlight;
    }
    if (m == 13 && id == 881) {
        a.albedo = float3(.39, .37, .342) * (.8 + .22 * noise(p.xy));
        a.glass = .044;
    } else if (m == 13) {
        a.albedo = float3(.48, .50, .513);
        a.glass = .135;
    }
    if (m == 14)
        a.albedo = float3(.042, .052, .065);
    if (m == 15)
        a.albedo = float3(.62, .29, .087);
    if (m == 17)
        a.albedo = float3(.53, .465, .375);
    if (m == 18) {
        a.albedo = float3(.252, .232, .211);
        if (abs(n.z) < .25) {
            float damp = smoothstep(-5.5, .85, p.z);
            float stone = hash(float2(x * .71 + floor(p.z * 1.8) * .5, p.z * 1.8), id);
            a.albedo *= .58 + .37 * damp + .23 * stone;
            a.albedo *= 1. - .24 * gridLine(p.z * 1.8, .023, fp * .84);
        }
    }
    if (m == 19 || m == 23 || m == 24) {
        a.albedo = mix(float3(.087, .093, .10), float3(.315, .307, .285), v);
        if (m == 23)
            a.albedo *= float3(1, .64, .45);
        if (m == 24)
            a.albedo *= 1.23;
        float sc = gridLine(p.x * .43, .018, fp * .23) + gridLine(p.y * .29, .019, fp * .14);
        a.albedo *= (.72 + .23 * hash(p.xy * .32) + .21 * noise(p.xy * .113)) * (1. - sc * .19);
        if (m == 19 && abs(n.z) > .85) {
            float2 deck = p.xy * float2(.055, .077);
            float patch = hash(deck, id);
            float vents = (1. - gridLine(deck.x, .31, fp * .025)) * (1. - gridLine(deck.y, .27, fp * .04)) *
                          step(.76, patch);
            float bars = gridLine(deck.y * 21., .09, fp * .69);
            a.albedo = mix(a.albedo, float3(.067, .079, .087) + .097 * bars, vents);
        }
    }
    if (m == 26) {
        a.albedo = float3(.4);
        a.emission = float3(7.4, 4.3, 1.72) * l.dusk;
    }
    if (m == 21)
        a.emission = float3(5, .08, .01);
    if (m == 39)
        a.albedo = float3(.51, .009, .006);
    if (m == 37)
        a.albedo = float3(.021, .134, .25);
    a.albedo *= .96 + .08 * noise(p.xy * .81 + p.z * .3);
    return a;
}

inline float3 norm(Face f, float3 d) {
    float3 n = normalize(cross(f.b.xyz - f.a.xyz, f.c.xyz - f.a.xyz));
    return dot(n, d) > 0 ? -n : n;
}
inline float3 practical(float3 pos, float3 n, float3 albedo, thread const Day &l) {
    if (l.dusk < .5 || pos.z > 30.)
        return 0.;
    float pool = lanterns(pos.xy, l);
    float attenuation = exp(-.15 * abs(pos.z - 1.35));
    float3 amber = float3(1., .453, .127);
    float3 white = float3(1., .789, .56);
    float3 light = mix(amber, white, noise(.029 * pos.xy));
    return light * albedo * attenuation *
           ((1.24 * pool + .09 * pow(pool, .3)) * (.40 + .60 * noise(pos.xy * .038))) *
           (.61 + .56 * saturate(n.z));
}
inline float3 bounce(float3 p, float3 d, World world, device const Face *faces, thread const Day &l, float fp) {
    intersector<triangle_data> is;
    is.assume_geometry_type(geometry_type::triangle);
    auto hit = is.intersect(ray(p, d, .025, 4000.), world);
    if (hit.type == intersection_type::none) {
        if (d.z < -.03 && p.z > 0 && abs((p - d * p.z / d.z).y + 265) < 140)
            return float3(.22, .25, .26);
        return beyond(p, d, l, true);
    }
    Face b = faces[hit.primitive_id];
    float3 N = norm(b, d);
    float3 pos = p + d * hit.distance;
    Finish k = building(pos, N, d, int(b.a.w), uint(b.b.w), fp + .001 * hit.distance, l);
    float3 c = k.albedo * (l.fill * (.58 + .31 * N.z) + l.beam * saturate(dot(N, l.sun)) * .82) + k.emission;
    c += k.glass * l.sky * .67 + practical(pos, N, k.albedo, l);
    return haze(c, hit.distance, d, l);
}

inline float3 city(float3 eye, float3 d, World world, device const Face *faces, thread const Day &l, float cone,
                   thread float &t) {
    intersector<triangle_data> is;
    is.assume_geometry_type(geometry_type::triangle);
    is.force_opacity(forced_opacity::opaque);
    auto hit = is.intersect(ray(eye, d, .085, 6000.), world);
    t = hit.type == intersection_type::none ? 14500. : hit.distance;
    float water = (-5.68 - eye.z) / min(d.z, -.0001);
    float3 p = eye + d * water;
    float4 bank = l.relief.sample(groundSampler, atlasUV(p.xy));
    bool cut = abs(p.x) > 1389. && abs(p.x) < 2360.;
    bool continuation =
        cut && ((bank.x < .006 && bank.w > .03) ||
                (abs(p.x) < 1462. && abs(p.y + (p.x > 0. ? 723. : 55.)) < (p.x > 0. ? 117. : 92.)));
    if (water > 0 && water < t && d.z < 0. &&
        (continuation || (abs(p.x) < 1392. && p.y < 1446. && p.y > -1436.))) {
        t = water;
        float2 s = p.xy * float2(.27, .84);
        float2 delta = p.xy - float2(221., -376.8);
        float2 local = abs(float2(dot(delta, float2(.958, -.287)), dot(delta, float2(.287, .958))));
        float halfBeam = 9.24 - 8.91 * pow(saturate(local.x / 90.), delta.x < 0. ? 2.58 : 6.5);
        float edge = length(float2(max(0., local.x - 90.), max(0., local.y - halfBeam)));
        float contact = exp(-.51 * edge);
        float2 h =
            float2(noise(s), noise(s * 1.29 + 31.)) + float2(noise(s * 2.2 + 19.), noise(s * 3.1)) * .58 - .79;
        h += contact * float2(.58 * sin(edge * 4. + p.x), .27 * sin(edge * 5. + p.y * .67));
        float3 n = normalize(float3(h * float2(.044, .085), 1.));
        float3 ref = reflect(d, n);
        float f = .063 + .65 * pow(1. - saturate(dot(n, -d)), 4.);
        float3 c = bounce(p, ref, world, faces, l, t * cone * .87);
        c = clamp(c * mix(float3(.72, .722, .6), float3(.86, .913, .99), l.dusk), .046 - .045 * l.dusk,
                  .70 + 1.65 * l.dusk);
        if (l.dusk > .5) {
            float specks = noise(p.xy * float2(2.54, 4.91));
            float shimmer = pow(saturate(.17 + specks * .9 + .47 * h.x), 3.);
            float2 q = p.xy + d.xy * (10.9 + 7. * h.y) / max(.035, -d.z);
            float lamps = 0.;
            for (int j = -2; j <= 2; j++) {
                float2 test = mix(p.xy, q, 1. + .22 * j + .35 * h.y);
                lamps += lanterns(test, l) * (.275 - .068 * abs(float(j)));
            }
            c += mix(float3(.79, .43, .158), float3(.19, .36, .73), smoothstep(.52, .90, noise(p.xy * .069))) *
                 pow(lamps, 2.1) * shimmer;
            f = clamp(f * 1.41 + .12, .19, .86);
        }
        float g = pow(saturate(dot(ref, l.sun)), 520.);
        float3 river =
            mix(float3(.051, .063, .057) * (1. - .86 * l.dusk - .103 * l.night) * (.78 + .42 * noise(s * .08)), c,
                f) +
            l.beam * g * 2.5;
        float ox = dot(ref, normalize(float3(-.87, .36, .27)));
        river += float3(.26, .165, .084) * pow(saturate(ox), 114.) * (1. - l.dusk);
        if (l.dusk < .5 && shade(world, p + float3(0, 0, .04), l.sun, 350.))
            river *= .695;
        river *= 1. - .69 * contact;
        if (continuation)
            river =
                mix(river, float3(.091, .128, .157) * (1. - .90 * l.dusk), smoothstep(1360., 2270., abs(p.x)));
        return haze(river, t, d, l);
    }
    if (hit.type == intersection_type::none)
        return beyond(eye, d, l, true);
    Face a = faces[hit.primitive_id];
    float3 N = norm(a, d);
    int m = int(a.a.w);
    uint id = uint(a.b.w);
    p = eye + d * t;

    float nv = saturate(dot(-d, N));
    float fp = t * cone / max(.51, nv);
    Finish f = building(p, N, d, m, id, fp, l);
    float3 o = p + N * .021;
    float lambert = saturate(dot(N, l.sun));
    float direct = lambert > 0 && !shade(world, o, l.sun) ? lambert : 0;
    float openness = .72 + .27 * N.z;
    float ao = .56 + .44 * smoothstep(0., 11., p.z);
    if (t < 1500.) {
        float3 r = normalize(N + float3(.383, -.21, .76));
        float occluded = shade(world, o, r, 17.) ? .69 : 1.;
        float3 back = normalize(N + float3(-.66, .54, .25));
        ao *= occluded * (shade(world, o, back, 9.) ? .70 : 1.);
    }
    if (m == 5) {
        ao = .81;
        openness = .87 + .115 * N.z;
        direct = .63 * direct + .13 + .14 * saturate(N.z);
    }
    if (m >= 53 && m <= 54) {
        f.emission *= min(1., ao * 1.12);
        if (l.dusk > .5 && shade(world, o, normalize(N * .4 + float3(0., 0., -1.)), 3.1))
            f.emission *= .27;
    }
    float3 c = f.albedo * (ao * l.fill * openness + direct * l.beam) + f.emission;
    c += practical(p, N, f.albedo, l);
    if (l.dusk > .5 && m == 3) {
        float3 road = reflect(d, normalize(N + float3(.046 * noise(p.xy * .81), .054 * noise(p.xy * .36), 0.)));
        float path = clamp(5. / max(.03, road.z), .7, 47.);
        float v = lanterns(p.xy + road.xy * path, l);
        c += float3(.46, .232, .091) * v * v * (.46 + .45 * noise(p.xy * 2.6)) * pow(1. - nv, 2.);
    }
    if (f.glass > .015) {
        float3 n = N;
        if (m == 16) {
            float2 grad = normalize(p.xy - float2(289.5, 503.5));
            n = normalize(float3(grad, N.z / max(.08, length(N.xy))));
            if (dot(n, N) < 0)
                n = N;
        }
        float bx = abs(n.z) < .96 ? dot(p.xy, normalize(float2(-n.y, n.x))) : p.x;
        float2 cell = floor(float2(bx * .651, p.z * .272));
        n = normalize(n + float3(hash(cell), hash(cell + 725.), hash(cell - 13.)) * .003 - .0015);
        if (m == 50) {
            float2 module =
                floor(float2(dot(p.xy - float2(66., 144.), float2(.9864, -.16425)) / 1.33, (p.z - 9.54) / 4.01));
            n = normalize(n + .010 * float3(hash(module) - .5, 0., hash(module + 522.) - .5));
        }
        float3 ref = reflect(d, n);
        float3 mid = bounce(o, ref, world, faces, l, fp);
        if (id == 101 && m == 10) {
            float2 module = floor(float2(bx / 1.52, p.z / 3.53));
            mid *= .835 + .26 * hash(module, 42);
        }
        float3 tint = m == 13 ? float3(.96, .98, 1.) : float3(.69, .813, .926);
        float fres = f.glass + (.77 - f.glass) * pow(1. - nv, 4.);
        if (f.glass < .19)
            fres = min(fres, .28);
        c = mix(c, mid * tint, fres) + f.emission * fres;
        if (id == 101 && m == 10) {
            float sheen = smoothstep(.787, .998, dot(ref, normalize(float3(-.97, .31, .20))));
            c += float3(1.67, .825, .295) * sheen * smoothstep(.07, .49, f.glass) *
                 pow(saturate(p.z / 290.), .78) * (1. - l.dusk) * (.8 + .24 * hash(cell));
        }
        if (direct > 0)
            c += l.beam * pow(saturate(dot(ref, l.sun)), 1600.) * f.glass * 6.;
        if (id == 101 && p.z > 244. && m == 10) {
            float3 through = bounce(p + d * min(2.6, .52 / max(.1, nv)), d, world, faces, l, fp);
            c = mix(c, through, .54 * smoothstep(.01, .29, f.glass));
        }
    }
    return haze(c, t, d, l);
}
constexpr sampler linearFilter(coord::normalized, address::clamp_to_edge, filter::linear);
kernel void traceCity(constant Frame &f [[buffer(0)]], device const Face *faces [[buffer(1)]],
                      World world [[buffer(2)]], texture2d<float, access::sample> env [[texture(2)]],
                      texture2d<float> relief [[texture(3)]], texture2d<float> lamps [[texture(4)]],
                      texture2d<float, access::sample> old [[texture(0)]],
                      texture2d<float, access::write> dst [[texture(1)]], uint2 at [[thread_position_in_grid]]) {
    float2 size = f.options.xy, uv = (float2(at) + .5) / size;
    float2 q = (uv + (fract(f.jitter.xy) - .5) / size - .5) * float2(2, -2);
    Camera eye = f.now;
    float3 D = normalize(eye.forward.xyz + q.x * eye.right.xyz * eye.right.w + q.y * eye.up.xyz * eye.up.w);
    Day sun = lighting(f.options.z, env, relief, lamps);
    float t;
    float3 c = city(eye.eye.xyz, D, world, faces, sun, 2. * eye.up.w / size.y, t);
    if (f.options.w > .01) {
        Camera last = f.prev;
        float3 a = eye.eye.xyz - last.eye.xyz + D * t;
        float rot = dot(a, last.forward.xyz);
        float2 st = .5 + float2(.5, -.5) *
                             float2(dot(a, last.right.xyz) / last.right.w, dot(a, last.up.xyz) / last.up.w) /
                             max(.01, rot);
        float4 prev = old.sample(linearFilter, st);
        if (f.options.w > .91) {
            prev = old.sample(linearFilter, uv);
            c = mix(c, prev.xyz, f.options.w);
        } else if (rot > 0 && all(st >= 0) && all(st <= 1) && abs(prev.w - length(a)) < max(.2, t * .014)) {
            float w = f.options.w;
            if (w < .89)
                prev.xyz = clamp(prev.xyz, c * .55 - .065, c * 1.48 + .115);
            c = mix(c, prev.xyz, w);
        }
    }
    dst.write(float4(c, t), at);
}
inline float3 curve(float3 c) {
    c *= .99;
    return saturate((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14));
}
kernel void gatherLights(texture2d<float, access::sample> raw [[texture(0)]],
                         texture2d<float, access::write> dst [[texture(1)]],
                         uint2 pixel [[thread_position_in_grid]]) {
    float2 sz = float2(raw.get_width(), raw.get_height());
    float3 result = 0.;
    for (int y = 0; y < 2; y++)
        for (int x = 0; x < 2; x++) {
            float3 c = raw.sample(linearFilter, (float2(pixel) * 4. + float2(x, y) * 2. + 1.) / sz).rgb;
            float power = dot(c, float3(.26, .64, .10));
            result += min(c, 3.) * smoothstep(.057, .33, power);
        }
    dst.write(float4(result * .25, 1), pixel);
}
kernel void softenLights(texture2d<float, access::sample> raw [[texture(0)]],
                         texture2d<float, access::write> dst [[texture(1)]], constant float2 &axis [[buffer(3)]],
                         uint2 pixel [[thread_position_in_grid]]) {
    float2 sz = float2(raw.get_width(), raw.get_height());
    float2 uv = (float2(pixel) + .5) / sz;
    float3 c = raw.sample(linearFilter, uv).rgb * .218;
    for (int i = 1; i <= 4; i++) {
        float2 off = axis * (float(i) * 1.75 - .5) / sz;
        float w = i == 1 ? .233 : i == 2 ? .106 : i == 3 ? .042 : .010;
        c += w * (raw.sample(linearFilter, uv + off).rgb + raw.sample(linearFilter, uv - off).rgb);
    }
    dst.write(float4(c, 1.), pixel);
}
kernel void develop(constant Frame &f [[buffer(0)]], texture2d<float, access::sample> raw [[texture(0)]],
                    texture2d<float, access::write> dst [[texture(1)]], texture2d<float> lights [[texture(2)]],
                    uint2 at [[thread_position_in_grid]]) {
    float2 size = float2(dst.get_width(), dst.get_height()), uv = (float2(at) + .5) / size;
    float3 c = raw.sample(linearFilter, uv).xyz, neighbours = 0;
    float2 ix = float2(1, 0) / f.options.xy, iy = float2(0, 1) / f.options.xy;
    neighbours = (raw.sample(linearFilter, uv + ix).xyz + raw.sample(linearFilter, uv - ix).xyz +
                  raw.sample(linearFilter, uv + iy).xyz + raw.sample(linearFilter, uv - iy).xyz) *
                 .25;
    if (f.options.z >= 2.) {
        c += lights.sample(linearFilter, uv).rgb * .237 + max(neighbours - .12, 0.) * .077;
        c *= float3(1.035, 1.021, 1.017);
    } else
        c += clamp((c - neighbours) * .33, -.029, .048);
    float3 glare = max(neighbours - .81, 0.);
    c += min(glare, float3(2.)) * .018;
    c = curve(max(c, 0.) * (1.075 - .29 * dot(uv - .5, uv - .5)));
    c = pow(c, 1. / 2.2);
    c += (hash(float2(at)) - .5) * .005;
    dst.write(float4(c, 1), at);
}
