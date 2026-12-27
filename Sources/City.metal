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
    texture2d<float, access::sample> env;
    float3 sun, beam, fill, sky, horizon;
    float dusk;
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
inline Day lighting(float t, texture2d<float, access::sample> env) {
    Day l = {env};
    l.dusk = saturate(t - 1.0);
    float noon = saturate(t);
    l.sun = normalize(mix(float3(-.98, -.31, .236), float3(-.46, -.61, .75), noon - l.dusk));
    if (t > 1.)
        l.sun = normalize(float3(-.96, -.14, .14 - .23 * l.dusk));
    l.beam = mix(float3(1.76, 1.23, .74), float3(1.24, 1.16, 1.025), noon - l.dusk) * (1 - l.dusk);
    l.fill = mix(float3(.236, .275, .347), float3(.06, .087, .16), l.dusk);
    l.sky = mix(float3(.105, .25, .50), float3(.014, .024, .071), l.dusk);
    l.horizon = mix(float3(.69, .77, .89), float3(.26, .297, .48), l.dusk);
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
    return c;
}
inline float3 haze(float3 rgb, float t, float3 d, thread const Day &l) {
    float amount = 1. - exp(-max(t - 64., 0.) * .000052 - .00036 * max(0., t - 2060.));
    return mix(rgb, (l.horizon + float3(.27, .13, .02) * pow(saturate(dot(l.sun, d)), 4.)) * .47, amount);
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
// Distant context is an optical horizon, outside the surveyed, flyable model.
inline float3 beyond(float3 p, float3 d, thread const Day &l, bool detail) {
    if (d.z > .003)
        return atmosphere(d, l, detail);
    float z = max(1., p.z);
    float dist = min(26000., -z / min(-.0001, d.z));
    float2 q = p.xy + d.xy * dist;
    float block = hash(q * .022), small = hash(q * .111);

    float azimuth = atan2(d.x, d.y);
    float ridge = layers(d.xy * 14.) * .012 + hash(d.xy * 1250.) * .0018 - .010;
    float pc = d.z + (p.z - 18.) / 12000.;
    float w = smoothstep(ridge - .0006, ridge + .0011, pc);
    float city = layers(q * .006);
    float farHills = layers(d.xy * 7.);

    float farBlocks = hash(float2(atan2(d.y, d.x) * 244., 0.));
    float blockHeight = hash(float2(azimuth * 980., floor(dist / 53.)));
    float side = hash(float2(azimuth * 540., floor(dist / 101.)));
    float gable = step(.44, hash(q * .035));
    float3 town = float3(.16, .152, .144) *
                  (.22 * city + .48 * small + .39 * block + .41 * blockHeight + .22 * gable + .15 * side);
    town *= .44 + noise(q * .001) * .84;
    // A soft second ridge behind the built-up band prevents a horizontal cut edge.
    float h = hash(float2(azimuth * 650., 21.));
    float line = .0017 + layers(d.xy * 23.) * .005 + .004 * h;
    float second = smoothstep(line - .001, line + .0015, pc - ridge - (p.z - 10.) / 32000.);
    float3 hills = l.horizon * (.23 + .106 * farHills + .053 * farBlocks + .021 * h);
    float scale = hash(float2(azimuth * 560., floor(pc * 1200.)));
    float3 district = mix(float3(.065, .06, .052), float3(.21, .2, .17), h * .60 + .4 * scale);
    hills = mix(hills, district, second * .48);
    town = mix(town, hills, smoothstep(6250., 14900., dist)) * (1. - .8 * l.dusk);
    return mix(haze(town, 2940. + smoothstep(3900., 12000., dist) * 865., d, l), atmosphere(d, l, true), w);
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
    if (m == 45) {
        float path = layers(p.xy * .014);
        a.albedo = mix(float3(.06, .066, .069), float3(.26, .25, .215), path);
        return a;
    }
    if (m >= 40) {
        float2 st = float2(x / (1.89 + v), p.z / (3.25 + .38 * v2));
        float r = hash(st, id);
        float shadow = gridLine(st.x, .132, fp * .191), flooring = gridLine(st.y, .18, fp * .15);
        float wall = max(shadow, flooring);
        float3 stone = mix(float3(.154, .085, .066), float3(.54, .472, .395), v);
        if (m == 41 || m == 44)
            stone = mix(float3(.094, .124, .138), float3(.36, .35, .335), v2);
        float3 curtain = mix(float3(.029, .036, .05), float3(.109, .139, .155), r);
        a.albedo = mix(curtain, stone, wall) * (.8 + .23 * hash(floor(st / 5), id));
        if (abs(n.z) > .6) {
            a.albedo =
                mix(float3(.063, .06, .058), float3(.266, .253, .228), v2) * (.73 + .38 * hash(p.xy * .164, id));
            if (m == 43)
                a.albedo *= float3(1., .64, .47);
            return a;
        }
        a.emission = float3(.23, .132, .067) * (1. - wall) * step(.78, r) * l.dusk;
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
        float office = hash(float2(id + 8, floor(u.y)), id);
        float lit = (.12 + .88 * l.dusk) * (r2 > .58 && r > .22 && office > .19 ? (.34 + office * .66) : .016);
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
        a.emission = litColor * (1. - frame) * mix(.006 + .026 * l.dusk, lit, y) * (.28 + .116 * l.dusk);
        a.emission += litColor * (1. - frame) * strip * y * (.095 + .36 * l.dusk);
        if (id == 101 && p.z > 244.)
            a.emission = 0;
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
        a.albedo = float3(.37, .34, .305) * (.82 + .25 * hash(p.xy * .7));
        if (fp < .65)
            a.albedo *= 1. - .19 * max(gridLine(p.x, .012, fp * .52), gridLine(p.y * 1.5, .013, fp * .75));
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
    if (m == 5) {
        float f = layers(p.xy * .48 + p.z * .7);
        a.albedo = mix(float3(.018, .037, .011), float3(.17, .206, .042), f * f * 1.56) * (.61 + .61 * v);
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
        a.emission = float3(1.6, .91, .4) * l.dusk;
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
    c += k.glass * l.sky * .67;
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
    if (water > 0 && water < t &&
        ((abs(p.x) < 746. && p.y < 904 && p.y > -865.) ||
         (p.x > 740. &&
          abs(p.y + 545.91 + sin((p.x - 740.) * .0022) * 192.) < 133. + 22. * sin((p.x - 740.) * .003)) ||
         (p.x < -740. &&
          abs(p.y + 88.12 - sin((-p.x - 740.) * .0022) * 192.) < 111. + 22. * sin((-p.x - 740.) * .003)))) {
        t = water;
        float2 s = p.xy * float2(.27, .84);
        float2 h =
            float2(noise(s), noise(s * 1.29 + 31.)) + float2(noise(s * 2.2 + 19.), noise(s * 3.1)) * .58 - .79;
        float3 n = normalize(float3(h * float2(.044, .085), 1.));
        float3 ref = reflect(d, n);
        float f = .063 + .65 * pow(1. - saturate(dot(n, -d)), 4.);
        float3 c = bounce(p, ref, world, faces, l, t * cone * .87);
        c = clamp(c * float3(.72, .722, .6), .046, .70);
        float g = pow(saturate(dot(ref, l.sun)), 520.);
        float3 river = mix(float3(.051, .063, .057) * (1. - .85 * l.dusk) * (.78 + .42 * noise(s * .08)), c, f) +
                       l.beam * g * 2.5;
        float ox = dot(ref, normalize(float3(-.87, .36, .27)));
        river += float3(.26, .165, .084) * pow(saturate(ox), 114.) * (1. - l.dusk);
        if (l.dusk < .5 && shade(world, p + float3(0, 0, .04), l.sun, 350.))
            river *= .695;
        return haze(river, t, d, l);
    }
    if (hit.type == intersection_type::none)
        return beyond(eye, d, l, true);
    Face a = faces[hit.primitive_id];
    float3 N = norm(a, d);
    int m = int(a.a.w);
    uint id = uint(a.b.w);
    p = eye + d * t;
    if (m == 45 && t > 2100.)
        return beyond(eye, d, l, true);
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
    if (m == 5)
        ao = .63;
    float3 c = f.albedo * (ao * l.fill * openness + direct * l.beam) + f.emission;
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
    float3 exposed = haze(c, t, d, l);
    if (m >= 40 && t > 2260.)
        exposed = mix(exposed, beyond(eye, d, l, true), smoothstep(2260., 3420., t));
    return exposed;
}
constexpr sampler linearFilter(coord::normalized, address::clamp_to_edge, filter::linear);
kernel void traceCity(constant Frame &f [[buffer(0)]], device const Face *faces [[buffer(1)]],
                      World world [[buffer(2)]], texture2d<float, access::sample> env [[texture(2)]],
                      texture2d<float, access::sample> old [[texture(0)]],
                      texture2d<float, access::write> dst [[texture(1)]], uint2 at [[thread_position_in_grid]]) {
    float2 size = f.options.xy, uv = (float2(at) + .5) / size;
    float2 q = (uv + (fract(f.jitter.xy) - .5) / size - .5) * float2(2, -2);
    Camera eye = f.now;
    float3 D = normalize(eye.forward.xyz + q.x * eye.right.xyz * eye.right.w + q.y * eye.up.xyz * eye.up.w);
    Day sun = lighting(f.options.z, env);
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
kernel void develop(constant Frame &f [[buffer(0)]], texture2d<float, access::sample> raw [[texture(0)]],
                    texture2d<float, access::write> dst [[texture(1)]], uint2 at [[thread_position_in_grid]]) {
    float2 size = float2(dst.get_width(), dst.get_height()), uv = (float2(at) + .5) / size;
    float3 c = raw.sample(linearFilter, uv).xyz, neighbours = 0;
    float2 ix = float2(1, 0) / f.options.xy, iy = float2(0, 1) / f.options.xy;
    neighbours = (raw.sample(linearFilter, uv + ix).xyz + raw.sample(linearFilter, uv - ix).xyz +
                  raw.sample(linearFilter, uv + iy).xyz + raw.sample(linearFilter, uv - iy).xyz) *
                 .25;
    c += clamp((c - neighbours) * .33, -.029, .048);
    float3 glare = max(neighbours - .81, 0.);
    c += min(glare, float3(2.)) * .018;
    c = curve(max(c, 0.) * (1.075 - .29 * dot(uv - .5, uv - .5)));
    c = pow(c, 1. / 2.2);
    c += (hash(float2(at)) - .5) * .005;
    dst.write(float4(c, 1), at);
}
