#include <metal_stdlib>
#include <metal_raytracing>
using namespace metal;
using namespace raytracing;
typedef primitive_acceleration_structure World;
struct Face {
    float4 a, b, c;
};
struct FaceTable {
    device const packed_float3 *points;
    device const uint *indices, *attributes;
    device const uchar *profiles;
    uint first, count;
    Face operator[](uint i) const {
        uint tag = attributes[i];
        uint j = 3 * i;
        uint local = i - first;
        // Only the original district shells carry storey and use codes.
        // Other materials retain the old fourth component.
        float profile = float(tag >> 24);
        if (local < count) {
            // A wall is always two successive triangles. Its first byte
            // encodes use and storeys. If the second is 1..127 it locates
            // the front door. Repeated bytes describe unbroken elevations.
            uint meta = profiles[local];
            uint other = meta >= 128u ? local + 1u : local - 1u;
            if (meta != 0u && other < count) {
                uint pair = profiles[other];
                uint door = min(meta, pair);
                if (door > 0u && door < 128u)
                    meta = max(meta, pair) | (door << 8);
            }
            profile = float(meta);
        }
        return {float4(float3(points[indices[j]]), float(tag & 255)),
                float4(float3(points[indices[j + 1]]), float((tag >> 8) & 65535)),
                float4(float3(points[indices[j + 2]]), profile)};
    }
};
struct Camera {
    float4 eye, right, up, forward;
};
struct Frame {
    Camera now, prev;
    float4 options, jitter;
};
struct Day {
    texture2d<float, access::sample> env, relief, lamps, leaves, glow, planes;
    device const float4 *crowns;
    float3 sun, beam, fill, sky, horizon;
    float dusk, night;
};
// Specialise at pipeline creation. Metal can omit the other path entirely,
// including the four-direction ambient loop while the camera is moving.
constant bool movingView [[function_constant(0)]];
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
                    texture2d<float> lamps, texture2d<float> leaves, texture2d<float> glow,
                    texture2d<float> planes, device const float4 *crowns) {
    Day l = {env, relief, lamps, leaves, glow, planes, crowns};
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
    l.fill = mix(l.fill, float3(.045, .067, .107), l.night);
    l.horizon = mix(l.horizon, float3(.046, .075, .128), l.night);
    l.sky = mix(l.sky, float3(.004, .010, .021), l.night);
    return l;
}
#include "Weather.metal"
inline float3 haze(float3 rgb, float t, float3 d, thread const Day &l) {
    float amount = 1. - exp(-max(t - 64., 0.) * (.000064 + .000073 * l.dusk) - .00036 * max(0., t - 2060.));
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
inline float2 lampUV(float2 p) { return (float2(7650.,1800.)+float2(p.x,-p.y))/float2(8850.,3600.); }
inline float4 lampMap(float2 p, thread const Day &l) {
    float2 uv=lampUV(p);
    if (all(uv>=0.) && all(uv<=1.)) return l.lamps.sample(groundSampler,uv);
    float2 area=(p*float2(1.,-1.)+float2(12000.,10500.))/float2(22400.,20800.);
    float2 street=l.glow.sample(groundSampler,area).rg;
    return float4(street.x,.14*street.y,street.y*.72,0.);
}
inline float lanterns(float2 p, thread const Day &l) { return lampMap(p,l).x; }
inline float3 skyline(float3 p, float3 d, float3 base, float3 hazeSky, float ridge, thread const Day &l) {
    if (d.z > .026 || d.z < -.26)
        return base;
    float2 proj = normalize(d.xy);
    float2 across = float2(-proj.y, proj.x);
    float lateral = dot(p.xy, across);
    float advance = dot(p.xy, proj);
    float angle = atan2(d.y, d.x);
    float3 col = base;
    float clarity = 1. - smoothstep(.005, .022, d.z);
    float cloudShadow = layers(proj * 21.);
    for (int j = 23; j >= 0; --j) {
        float r = 1830. * exp2(float(j) * .122);
        // A camera beyond the old City radius can miss an entire ring.
        // Reject it before evaluating signed edge and footprint filters.
        if (abs(lateral) >= r) continue;
        float depth = sqrt(max(100., r * r - lateral * lateral)) - advance;
        if (depth < 300.) continue;
        float a = angle + asin(clamp(lateral / r, -1., 1.));
        float u = (a / PI + .5) * floor(PI * r / (17. + 12. * rand(j + 815))) + float(j) * 47.;
        float key = hash(float2(u, j), 172);
        float h = 4. + key * key * 15. + step(.981, key) * (key - .981) * 1493.;
        h *= .84 + .36 * cloudShadow;
        float z = p.z + depth * d.z / max(.81, length(d.xy)) + (hash(float2(u, j), 921) - .5) * 10.;
        z -= ridge * r * smoothstep(2500., 9500., r) * .85;
        float bias = hash(float2(u, j), 313);
        float width = .102 + .13 * bias;
        float frac = fract(u);
        float footprint = depth * .00063;
        float outline = smoothstep(.0, width, frac) * (1. - smoothstep(.91, 1., frac));
        float mask =
            smoothstep(-footprint, footprint, z) * (1. - smoothstep(h - footprint, h + footprint, z)) * outline;
        if (mask > .01) {
            float light = step(.721 - bias * .41, frac) * (.34 + .51 * bias);
            float rooftop = smoothstep(h - .96 - footprint, h + footprint, z);
            float3 paint = mix(float3(.101, .089, .079), float3(.222, .217, .201), bias);
            float3 building = (.49 + .39 * hash(float2(u, z * .237)) + .45 * cloudShadow) * paint *
                              (float3(.282, .328, .416) + float3(.673, .537, .358) * light + .27 * rooftop);
            float floorLight = hash(float2(u * 3., z * .25), j + 825);
            float3 lamps = float3(.131, .085, .041) * step(.85, floorLight) * (.2 + key * .93);
            building = mix(building, building * float3(.048, .078, .162) + lamps, l.dusk);
            float fade = saturate(1. - exp(-.000078 * max(0., depth - 1118.)));
            building = mix(building, hazeSky * .58, fade);
            building = mix(building,base,.70*smoothstep(2700.,7500.,depth));
            col = mix(col, building, clarity * mask * .72 * (1. - smoothstep(6200., 10100., r)));
        }
    }
    return col;
}
__attribute__((noinline)) float3 beyond(float3 p, float3 d, thread const Day &l, bool detail) {
    float3 sky = atmosphere(d, l, detail);
    if (d.z > .109)
        return sky;
    float2 border = (select(float2(-1390, -1435), float2(1390, 1445), d.xy >= 0.) - p.xy) /
                    select(d.xy, float2(.0001), abs(d.xy) < .0001);
    bool inside = abs(p.x) < 1390. && p.y > -1435. && p.y < 1445.;
    float start = inside ? max(.1, min(border.x, border.y)) : .1;
    // At the western join, march past the detailed street tile before sampling distant roofs.
    float2 ray = select(d.xy, float2(.0001), abs(d.xy) < .0001);
    float2 exitPoint = p.xy + start * d.xy;
    if (exitPoint.x <= -1389.99 && exitPoint.x > -7490. && exitPoint.y > -1660. && exitPoint.y < 784.) {
        float2 limit = (select(float2(-7490.,-1660.), float2(-1390.,784.), ray >= 0.) - p.xy) / ray;
        start = max(start, min(limit.x,limit.y));
        if (ray.x > 0. && limit.x < limit.y)
            start = max(start,min(border.x,border.y));
    }
    // Rays leaving the two connected north-west tiles should not meet an
    // imaginary backdrop facade in the middle of the adjoining street.
    float2 next = p.xy + (start+.02)*ray;
    if (next.x >= -7490. && next.x <= -2150. && next.y >= 420. && next.y <= 1710.) {
        float2 span = (select(float2(-7490.,420.),float2(-2150.,1710.),ray>=0.)-p.xy)/ray;
        start = max(start,min(span.x,span.y));
    }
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
        mix(float3(.372, .427, .482), mix(float3(.019, .031, .061), float3(.042, .044, .073), l.night), l.dusk);
    float3 suburb = float3(.13, .114, .097) * (.23 + middle * .38 + small * .66 + .37 * fleck) * (.42 + blocks);
    float3 lights = float3(.24, .118, .049) * smoothstep(.79, .99, fleck) * (.14 + smoothstep(.52, .72, blocks));
    suburb = mix(suburb, suburb * float3(.056, .085, .16) + lights, l.dusk);
    float distanceWeight = mix(.049, .61, smoothstep(2400., 14500., viewDistance)) + .057 * (blocks - .5);
    distanceWeight = mix(distanceWeight, .973, smoothstep(11900., 20900., viewDistance));
    float3 distant = mix(mix(suburb, fog, distanceWeight), sky, cloud);
    if (detail)
        distant = skyline(p, d, distant, fog, ridge, l);
    // Blend distant roof tones into the same air as the ray-traced skyline.
    float fadeDistance = smoothstep(1200.,3400.,viewDistance) * (1.-cloud);
    distant = mix(distant,haze(distant,min(4700.,viewDistance),d,l),fadeDistance);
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
    float3 lamps = float3(.332, .207, .098) * lamp +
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
#include "Windows.metal"
#include "Bank.metal"
#include "Praed.metal"
#include "Street.metal"
// River elevations. All cut lines are in metres and fade when smaller than the pixel footprint.
__attribute__((noinline)) Finish riverSurface(Face face, float3 p, float3 n, uint id, float fp, thread const Day &l) {
    float night = l.dusk;
    float h = p.z;
    float2 stone = p.xy - float2(-2432.5,-882.46);
    float2 local = float2(dot(stone,float2(.99169,-.12864)),dot(stone,float2(.12864,.99169)));
    if (id == 62480u) {
        float u = abs(n.x) > abs(n.y) ? local.y : local.x;
        float2 course = float2(u*4.86,h*6.72);
        course.x += floor(course.y)*.5;
        float shade = .89+.19*noise(float2(u*.18,h*.63));
        float lap = (.16*gridLine(course.y,.063,fp*5.)+.076*gridLine(course.x,.048,fp*4.))
                    * (1.-smoothstep(.05,.24,fp));
        float3 tile = float3(.205,.082,.049)*(shade-lap);
        return Finish{tile,tile*float3(.107,.068,.039)*night,.023,.82};
    }
    if (id == 62481u) {
        float u = abs(n.x)>abs(n.y)?local.y:local.x;
        float row = h/(h<5.73?.484:.658);
        float2 uv = float2(u*.84+floor(row)*.5,row);
        float joint = max(gridLine(uv.y,.016,fp*1.63),gridLine(uv.x,.011,fp*.83));
        float3 limestone = float3(.714,.659,.551)*(.932+.087*hash(floor(uv),31)+.052*noise(float2(u*.79,h*.23))-.18*joint);
        float graze = pow(.5+.5*cos(u*1.499),3.)*exp(-abs(h-6.11)*.125);
        float3 wash = limestone*float3(1.,.71,.43)*night*(.058+.235*graze+.077*exp(-abs(h-19.)*.328));
        return Finish{limestone,wash,.013,.76};
    }
    if (id == 62487u) {
        float transom=gridLine(p.x/2.5,.048,fp*.4);
        float3 light=mix(float3(.36,.275,.172),float3(.105,.143,.159),.5+.5*sin(p.x*.19+p.y*.092));
        return Finish{float3(.058,.106,.148),light*night*(1.-transom),.27,.184};
    }
    if (id == 62483u)
        return Finish{float3(.87,.77,.56),float3(1.,.59,.258)*(.12+1.84*night),.038,.4};
    if (id == 62485u || id == 62486u) {
        float along = abs(n.x)>.65?p.y:p.x;
        float seam = gridLine(h*5.4,.107,fp*5.);
        float3 metal = (id==62485u?float3(.49,.54,.59):float3(.119,.144,.16))*(.97-.37*seam+.04*noise(p.xy*.78));
        float warmth = .017+.012*cos(along*.78);
        return Finish{metal,metal*warmth*night,.134,.47};
    }
    // Each glazing quad uses its own bounds. Both triangles share the same room and blinds.
    float3 lo = min(face.a.xyz,min(face.b.xyz,face.c.xyz));
    float3 hi = max(face.a.xyz,max(face.b.xyz,face.c.xyz));
    float2 size = max(float2(length(hi.xy-lo.xy),hi.z-lo.z),float2(.01));
    float2 uv = float2(length(abs(p.xy-(hi.xy+lo.xy)*.5)),h-lo.z)/size;
    float2 cell = floor(float2((hi.x+lo.x)*.147+(hi.y+lo.y)*.109,lo.z*.341));
    float suite = hash(cell,id);
    float lamp = hash(floor(float2(lo.x+lo.y*.779,lo.z)),13);
    float2 aa = clamp(fp/size,.002,.39);
    float edge = max(smoothstep(.448-aa.x,.448+aa.x,uv.x),smoothstep(.446-aa.y,.446+aa.y,abs(uv.y-.5)));
    float mullion = 1.-smoothstep(.016-aa.x,.016+aa.x,uv.x);
    float crossbar = 1.-smoothstep(.019-aa.y,.019+aa.y,abs(uv.y-.629));
    float bars = max(edge,max(mullion,crossbar)*(1.-smoothstep(.085,.31,fp)));
    float blind = smoothstep(.935-.35*lamp-aa.y,.935-.35*lamp+aa.y,uv.y)*step(.47,lamp);
    bool historic = id==62482u;
    float3 hue = mix(float3(1.,.656,.349),float3(.665,.814,1.),historic?.103:.24+.69*lamp);
    float lit = smoothstep(.57,.77,suite+.21*(lamp-.4));
    float3 room = hue*(.56+.47*lamp)*lit*(1.-.69*blind)*night;
    float3 paint = historic?float3(.51,.482,.41):float3(.155,.177,.192);
    return Finish{mix(float3(.044,.064,.092)+.146*blind,paint,bars),room*(historic?.67:.227)*(1.-bars),.213*(1.-bars),.22};
}
inline bool dwellingWall(int m, uint id) {
    return m == 33 && ((id >= 49204u && id < 49604u) || (id >= 49804u && id < 50004u));
}
// North Quay. The same glazing, frit and ceramic fins are visible from both the dock and the air.
__attribute__((noinline)) Finish quayFinish(float3 p, float3 n, uint id, float fp, thread const Day &l) {
    float s=dot(p.xy-float2(4643.04,-428.22),float2(.9852,-.1714));
    float t=dot(p.xy-float2(4643.04,-428.22),float2(.1714,.9852));
    float u=abs(dot(n.xy,float2(.1714,.9852)))>.59 ? s:t;
    float h=p.z;
    float dn=l.dusk;
    float3 amber=float3(1.,.662,.322);
    float3 silver=float3(.582,.735,.929);
    if (id<=64644u) {
        float3 c=id==64640u?float3(.031,.081,.128):float3(.073,.126,.157);
        float join=gridLine(u*.69,.027,fp*.701);
        float mottled=hash(float2(floor(u*.69),floor(h*.23)),id);
        float glow=id==64641u?.25:id==64642u?.189:id==64643u?.34:id==64644u?.085:0.;
        float3 lamp=id==64642u?silver:id==64644u?float3(.492,.627,.746):amber;
        float blind=smoothstep(.26,.31,fract(h*1.82));
        float depth=mix(.68+blind*.24,1.,smoothstep(.04,.32,fp));
        float3 interior=lamp*glow*dn*(.62+.53*mottled)*depth;
        return Finish{c*(.95+.14*mottled-.67*join),interior*(1.-join*.84),id==64640u?.61:.325,.102};
    }
    if(id==64645u || id==64646u) {
        float rib=gridLine(h*.85,.02,fp);
        float3 ceramic=id==64645u?float3(.57,.179,.082):float3(.722,.451,.282);
        ceramic*=.91+.15*hash(floor(float2(u*2.,h*.207)),id)-.38*rib;
        return Finish{ceramic,ceramic*dn*(.16+.077*noise(float2(u*.39,h*.06))),.088,.38};
    }
    if(id==64647u || id==64648u){
        float3 c=mix(float3(.297,.432,.511),float3(.74,.806,.82),id==64647u?.43:.81);
        float etch=gridLine(s*.51,.016,fp*.7);
        float3 glow=mix(float3(.202,.207,.201),float3(.83,.639,.357),.47+.3*noise(float2(s*.093,t*.23)));
        return Finish{c*(1.-etch*.23),glow*dn*(id==64647u?.218:.295),.251,.281};
    }
    if(id==64649u) {
        float3 oak=float3(.711,.427,.173)*(.86+.18*noise(float2(s*.75,t*5.7)));
        return Finish{oak,oak*dn*.231,.031,.534};
    }
    if(id==64650u) {
        float patch=noise(float2(s*.132,t*.14));
        float joint=max(gridLine(s*.167,.008,fp*.17),gridLine(t*.13,.008,fp*.14));
        float3 hardstanding=float3(.313,.282,.237)*(.76+.265*patch+.146*noise(p.xy*1.93)-joint*.31);
        return Finish{hardstanding,hardstanding*dn*.096,.026,.805};
    }
    return Finish{float3(.765,.708,.628),amber*dn*.81,.052,.3};
}
__attribute__((noinline)) Finish building(Face face, float3 p, float3 n, float3 d, int m, uint id, float fp, thread const Day &l) {
    if (m==235 && id>=64640u && id<=64651u && p.x>4200. && p.x<5120. && p.y> -870. && p.y< -215.)
        return quayFinish(p,n,id,fp,l);
    if (m==1 && id==61324u)
        return Finish{float3(.162,.137,.118),float3(.007,.006,.005)*l.dusk,.022,.7};
    if (m==1 && id==61323u) {
        float joint=gridLine(p.x*.306+p.y*.534,.012,fp*.615);
        float3 aggregate=float3(.589,.511,.414)*(.881+.193*noise(p.xy*6.)-.21*joint);
        return Finish{aggregate,aggregate*float3(.084,.058,.038)*l.dusk,.014,.689};
    }
    if (id==2942u && m==216 && p.z>25.) {
        return Finish{float3(.097,.245,.192),float3(.011,.042,.032)*l.dusk,.197,.46};
    }
    if (id==881u && m==232) {
        float seam=gridLine(p.x*.801,.043,fp*.801);
        float3 zinc=float3(.646,.693,.715)*(.951+.048*noise(p.xy*.641)-.31*seam);
        float r=dot(n.xy,float2(.38,.925));
        return Finish{zinc,zinc*float3(.061,.061,.058)*max(.08,.89+1.4*r)*l.dusk,.129,.416};
    }
    if (id==50600u && p.z>212.34 && p.z<234.85 && (m==227 || m==176)) {
        // The steel pyramid catches the grazers at its foot. Keep the apex dark.
        float3 metal=float3(.498,.55,.604)*(.92+.085*noise(p.xy*1.21));
        float ledge=exp(-.139*(p.z-212.34));
        return Finish{metal,metal*float3(.421,.446,.474)*ledge*l.dusk,.199,.36};
    }
    if (id>=61310u && id<=61323u && m>=167 && m<=170) {
        float u=dot(p.xy,float2(-n.y,n.x)), z=p.z;
        float3 body = m==167?float3(.361,.251,.151):m==168?float3(.267,.14,.083):
                      m==169?float3(.309,.098,.063):float3(.495,.386,.284);
        bool concrete=id==61310u;
        float v=z*(concrete?.77:12.84);
        float2 q=float2(u*(concrete?.31:4.49)+floor(v)*.5,v);
        float joint=max(gridLine(q.x,.022,fp*(concrete?.3:4.49)),gridLine(v,.033,fp*(concrete?.77:12.84)));
        float streak=noise(float2(u*.82,z*.057));
        float3 brick=body*(.79+.183*streak+.135*hash(floor(q),16)-.32*joint);
        float pool=.038+.154*exp(-.156*max(0.,z-2.5))*pow(.5+.5*cos(.76*u),2.);
        return Finish{brick,brick*float3(1.,.702,.368)*l.dusk*pool,.017,.75};
    }
    if (m==235 && id>=62480u && id<=62487u) return riverSurface(face,p,n,id,fp,l);
    if (dwellingWall(m, id))
        return dwelling(p,n,d,face,fp,l);
    if (m==88) m=120;
    if (m==190 && (id==54804u || id==54805u || id==54807u) && abs(p.x+3313.)<36. && abs(p.y+3043.)<36.) {
        // Tensioned ETFE over the curtain wall. The printed dot pattern
        // converges on its area average before the pattern is subpixel.
        float2 uv = float2(id==54804u ? p.x : p.y,p.z);
        float scale = fp / max(.22,abs(dot(n,d)));
        float coverage = .52;
        if (scale < .041) {
            float2 cell = uv * 23.;
            cell.x += .5 * fmod(abs(floor(cell.y)),2.);
            float distance = length(fract(cell)-.5);
            float w = max(.015,scale*12.);
            float dotMask = 1.-smoothstep(.407-w,.407+w,distance);
            coverage = mix(dotMask,.52,smoothstep(.009,.041,scale));
        }
        float under = smoothstep(-.16,.12,-n.z);
        float3 coating = mix(float3(.745,.807,.843),float3(.399,.465,.509),under);
        float3 wall = float3(.069,.134,.216);
        float3 cloth = mix(wall,coating,coverage);
        float sky = smoothstep(-.5,.7,reflect(d,n).z);
        float3 back = mix(float3(.025,.034,.049),float3(.09,.121,.148),sky);
        return Finish{cloth,back*(.20+.29*l.dusk),.041+.048*sky,.50};
    }
    // Letter edges and recessed strips between adjacent north-facing bays.
    // The material and parcel pair is constrained to the riverfront because
    // parcel keys can coincide with those of unrelated objects.
    if (m==215 && (id==7055u || id==6992u) &&
        p.x > -1696. && p.x < -1484. && p.y > -172. && p.y < -141. && p.z > 7.8) {
        float power = id==6992u ? .42 : p.z > 48.1 ? .99 : .466;
        return Finish{float3(.058,.153,.289),float3(.074,.304,1.32)*power*l.dusk,.161,.177};
    }
    // The Oxo arcade, riverside bars and pub. Restrict the fit-out to lower
    // panes and the elevated dining room. Use the existing interior sample.
    if ((m==201 || m==207) && (id==6992u || id==7055u || id==17373u || id==31654u) &&
        abs(p.x+1548.)<151. && abs(p.y+190.)<46. &&
        (p.z<4.2 || (id==31654u && p.z<14.38) || (id==6992u && p.z>27.1 && p.z<32.16))) {
        bool pub=id==31654u, oxo=id==6992u;
        bool dining=oxo && p.z>27.1;
        float2 axis=normalize(float2(-n.y,n.x)+float2(.000001,0));
        float along=dot(p.xy+float2(1548.,190.),axis);
        float facing=max(.21,abs(dot(n,d)));
        float2 slope=float2(dot(d.xy,axis),d.z)/facing;
        float2 panel=float2(pub?1.94:oxo?1.48:1.63,pub?4.608:dining?5.11:oxo?3.45:4.28);
        float2 local=float2(along,p.z-(dining?27.14:.097));
        float2 uv=(local+.09*slope)/panel;
        Suite room=rooms(uv,slope,panel,fp,id,false,true,l);
        float3 timber=pub?float3(.163,.078,.036):float3(.081,.073,.063);
        float3 tint=timber*.34+room.daylight*float3(1.17,.92,.74);
        float3 light=room.radiance*(.203+.793*l.dusk);
        // Bar pendants and short rows of shelving sit at different depths.
        if (fp<.24 && id!=17373u) {
            float2 nearPlane=float2(along,fract(local.y/panel.y)*panel.y)+slope*1.14;
            float2 back=nearPlane+slope*1.53;
            float band=slot(back.y,1.49,.676,fp);
            float shelf=gridLine(back.y*2.08,.064,2.08*fp)*band;
            float jars=slot(fract(back.x*5.11),.5,.307,5.11*fp)*slot(fract(back.y*2.08),.293,.262,2.08*fp)*band;
            float bulb=slot(fract(nearPlane.x*.611),.5,.042,fp*.611)*slot(nearPlane.y,2.51,.12,fp);
            float shade=slot(fract(nearPlane.x*.611),.5,.093,fp*.611)*slot(nearPlane.y,2.639,.068,fp);
            float detail=1.-smoothstep(.06,.24,fp);
            float3 honey=float3(1.,.549,.227);
            tint=mix(tint,timber,.546*shelf*detail);
            tint+=detail*(.044*jars+.079*shade)*honey;
            light+=detail*(.22+.78*l.dusk)*(.072*jars+.062*shelf+1.62*bulb+.192*shade)*honey;
        }
        return Finish{tint,light,(dining?.198:pub?.104:.127)-.045*room.blinds,.196};
    }
    if ((id==31341u || id==31344u || id==32906u || id==51699u) &&
        abs(p.x+1499.)<107. && abs(p.y+252.)<62. &&
        (m==191 || m==201 || (id==31341u && (m==188 || m==207)) || (id==31344u && m==222)))
        return southGlass(face,p,n,d,m,id,fp,l);
    if (m==181 && id==55705u) {
        float stain=.72+.27*noise(p.xy*1.73)+.17*noise(p.xy*8.5);
        float3 green=float3(.111,.369,.299)*stain;
        return Finish{green,green*.035*l.dusk,.12,.43};
    }
    if (m==181 && id==51671u) {
        float span=dot(p.xy+float2(8992.125,8478.463),float2(.8902128,.455545)) + 105.7;
        float fold=gridLine(span/.652,.036,fp*1.29);
        float3 panel=float3(.27,.285,.137)*(.93+.123*noise(p.xy*.7)-.18*fold);
        return Finish{panel,float3(0.),.038,.47};
    }
    if (m==194 && ((id>=51000u && id<=51001u) || (id>=51200u && id<=51201u) ||
                   (id>=51300u && id<=51301u) || (id>=51800u && id<=51801u) || (id>=52000u && id<=52001u) ||
                   (id>=54700u && id<=54701u) || (id>=54900u && id<=54903u) ||
                   (id>=55100u && id<=55103u))) {
        float3 grass = (id&1u) ? float3(.073,.271,.053) : float3(.096,.319,.072);
        if (id==51300u || id==51301u || id==55100u || id==55101u)
            grass = (id&1u) ? float3(.132,.223,.054) : float3(.162,.262,.071);
        if (id==54900u || id==54901u)
            grass = (id&1u) ? float3(.103,.247,.053) : float3(.129,.291,.071);
        if (id==54902u || id==55102u) grass=float3(.42,.31,.135);
        if (id==54903u || id==55103u) grass=float3(.245,.281,.108);
        grass *= .898+.165*noise(.6*p.xy)+.043*noise(p.xy*32.);
        Finish turf = {grass,grass*(.386*l.dusk),.006,.72};
        return turf;
    }
    if (m==129 && id==51821u) {
        Finish red = {float3(.45,.02,.025)*(.86+.29*noise(p.xy*7.)),float3(.03,.001,.002)*l.dusk,.009,.74};
        return red;
    }
    if (m==224 && (id==51320u || id==51520u)) {
        float3 green=float3(.018,.11,.052)*(.81+.39*noise(p.xy*7.));
        Finish seat={green,green*(.086*l.dusk),.041,.38};
        return seat;
    }
    if (m==185 && ((id>=52000u && id<52400u) || (id>=54700u && id<54900u))) {
        Finish seat = {float3(.015,.083,.411)*(.85+.33*noise(p.xy*4.5)),float3(0.),.052,.3};
        return seat;
    }
    if(onPraed(id,p) && m>=200 && m<240)
        return praedFinish(p,n,d,m,id,fp,l);
    // Reflected hits also need the City road mapping.
    if (m == 3 || m == 4 || m == 8) m = m==3 ? 104 : m==4 ? 107 : 108;
    if (m==120 && (id==59211u || id==59212u)) {
        float2 uv=float2(p.x+3478.+.59*(p.y-33.),p.z-6.35);
        float wave=sin(uv.x*.37+uv.y*.52)+.62*cos(.52*uv.x-.19*uv.y);
        float band=smoothstep(-.22,.21,wave);
        float3 tone=id==59211u ? mix(float3(.025,.078,.36),float3(.046,.78,.87),band)
                               : mix(float3(.78,.019,.063),float3(1.,.214,.023),band);
        float grain=1.-.16*(1.-smoothstep(.016,.052,fp))*step(.73,fract(p.z*14.));
        Finish sign={tone*.35,tone*grain*(.78+.57*l.dusk),.05,.37};
        return sign;
    }
    // The park edge and the two station districts. Keep these finishes exclusive
    // to their geometry. Floor lines use the same datums as the actual ledges.
    if ((id>=61600u && id<=61605u) || (id>=61700u && id<61953u)) {
        bool terrace=id==61600u, bronze=id==61601u, hotel=id==61602u;
        bool office=id==61603u || id==61605u;
        float2 axis=float2(-n.y,n.x);
        float2 anchor=bronze?float2(-7073.,66.):terrace?float2(-6765.,125.):
                      hotel?float2(-6338.,636.):float2(-3740.,-1418.);
        float x=dot(p.xy-anchor,axis);
        if (m==120) {
            float foot=bronze?4.1:hotel?4.43:terrace?4.37:id==61603u || id==61604u?8.3:4.21;
            float pitch=bronze?3.36:hotel?4.:id==61603u?36.58/11.:id==61604u?43.3/13.:id==61605u?3.571:3.36;
            bool shop=p.z<4.1 && !terrace;
            float2 slope=float2(dot(d.xy,axis),d.z)/max(.228,abs(dot(d,n)));
            float2 panel=float2(shop?1.74:terrace?2.77:office?1.482:1.951,shop?3.18:pitch);
            float z=shop?p.z-.19:p.z-foot;
            if(terrace && !shop) z=p.z<4.37?p.z-.8:p.z<8.45?p.z-4.42:p.z-8.46+6.72;
            float2 uv=float2(x,z)/panel;
            Suite inner=rooms(uv+.073*slope/panel,slope,panel,fp,id,office,shop,l);
            float3 base=(office?float3(.024,.056,.073):float3(.029,.041,.053))+
                       (.344+.124*inner.blinds)*inner.daylight;
            float3 lit=inner.radiance*(.072+1.19*l.dusk);
            if(shop) {
                // Shelves at two depths, book spines, labels and warm recessed spots.
                float2 q=float2(x,p.z)+slope*.854;
                bool cafe=bronze || id==61604u || id==61937u ||
                          (p.y>665. && p.y<695. && (p.x< -6254.6 || p.x> -6246.5));
                float mode=hash(floor(p.xy/5.),id+51u);
                float view=1.-smoothstep(.037,.219,fp);
                if (!hotel && !cafe && mode>.674) {
                    float2 cell=q/float2(.108+.122*rand(id),.369+.091*rand(id+7u));
                    float h=hash(cell,id+43u);
                    float rack=view*step(.71,q.y)*step(q.y,2.32);
                    float box=slot(fract(cell.x),.5,.227+h*.167,fp*2.1)*
                              slot(fract(cell.y),.374,.106+h*.212,fp)*step(.16,h);
                    float shelf=slot(fract(cell.y),.046,.039,fp);
                    float3 stock=mix(float3(.198,.047,.016),float3(.672,.516,.297),h);
                    lit+=rack*(box*stock+float3(.67,.42,.27)*shelf)*(.069+.27*l.dusk);
                } else if (!hotel) {
                    // A second parallax plane places pendants behind the counter.
                    float2 back=q+.932*slope;
                    float u=fract(back.x/(1.21+.361*rand(id)));
                    float ht=2.29+.17*hash(float2(floor(back.x),0.),id+53u);
                    float cord=slot(u,.5,.009,fp)*step(ht,back.y);
                    float shade=slot(u,.5,.113+.22*(ht-back.y),fp*.7)*slot(back.y,ht,.112,fp);
                    float glow=slot(u,.5,.111,fp*.67)*slot(back.y,ht-.098,.036,fp);
                    float line=slot(q.y,1.081,.044,fp);
                    float counter=slot(q.y,.892,.157,fp);
                    float hut=slot(fract(q.x*.39),.5,.29,fp)*slot(q.y,1.58,.287,fp);
                    float menu=hut*slot(fract(q.y*12.),.516,.052,fp*7.)*step(.24,hash(q*19.,id));
                    lit*=1.-view*.63*saturate(hut+counter+cord);
                    lit+=view*float3(.774,.426,.201)*(.17+.89*l.dusk)*
                         (.35*shade+glow+.104*counter+.22*line+.42*menu);
                }
                lit+=float3(.18,.101,.039)*slot(p.z,2.89,.036,fp)*(.38+l.dusk);
            }
            Finish glass={base,lit,(shop?.237:office?.438:.376)-.092*inner.blinds,.113};
            return glass;
        }
        if(m==125 || m==126 || m==127 || m==181 || (bronze && m==115)){
            float3 c=m==125?float3(.225,.023,.023):m==126?float3(.017,.087,.058):
                     m==127?float3(.213,.352,.157):m==115?float3(.45,.256,.145):float3(.188,.091,.042);
            c*=.916+.119*noise(p.xy*.77+p.z*1.3);
            Finish coat={c,c*.058*l.dusk,m==181?.238:.081,m==181?.272:.419};
            return coat;
        }
        if((terrace || hotel || id==61604u) && (m==171 || m==172 || m==173)) {
            float3 pale=terrace?float3(.758,.72,.637):hotel?float3(.663,.547,.396):float3(.649,.583,.488);
            float join=gridLine(p.z/(p.z<4.11?.391:.621),.012,fp);
            float wear=.944+.051*noise(float2(x*.721,p.z*3.2))+.045*noise(p.xy*5.7);
            pale*=wear*(m==172?1.098:m==173?.674:1.)*(1.-(p.z<4.1?.269:.102)*join);
            float pool=pow(max(.0,cos(x*1.43)),6.)*exp(-.337*abs(p.z-4.11));
            Finish stucco={pale,pale*float3(1.,.674,.409)*l.dusk*(.057+.291*pool),.042,.609};
            return stucco;
        }
    }
    if (id>=60500u && id<=60502u && (m==171 || m==172 || m==173 || m==175)) {
        float2 axis=id==60500u?float2(.216,-.976):id==60501u?float2(.998,.063):float2(.541,-.841);
        float2 q=float2(dot(p.xy,axis),dot(p.xy,float2(-axis.y,axis.x)));
        if (abs(n.z)>.9 && p.z>(id==60502u?50.9:95.8)) {
            float2 cell=q/(m==175 ? float2(2.67,.59):float2(.673,.673));
            float seam=max(gridLine(cell.x,.014,fp*.69),gridLine(cell.y,.021,fp*.96));
            float3 roof=m==175?float3(.13,.154,.174):float3(.379,.354,.302);
            roof*=(.75+.2*noise(q*.89)+.231*hash(cell,15))*(1.-.48*seam);
            Finish deck={roof,roof*l.dusk*.044,.032,.74};
            return deck;
        }
        if (m==175 && id==60502u) {
            float3 steel=float3(.304,.323,.333)*(.934+.116*noise(p.xy*6.+p.z));
            Finish web={steel,steel*l.dusk*.105,.103,.28};
            return web;
        }
    }
    // Floor heights follow the actual three model envelopes. Read
    // the blinds and partitions behind the glass from the view direction.
    if (id>=60500u && id<=60502u && m==120) {
        bool homes=id==60501u, steel=id==60502u;
        float foot=steel?8.:homes?5.82:6.56;
        float pitch=steel?43./12.:homes?90.39/28.:89.34/26.;
        float2 centre=steel?float2(-6471.,1008.):homes?float2(-6085.,1197.):float2(-3954.,-1391.);
        float2 axis=float2(-n.y,n.x);
        float along=dot(p.xy-centre,axis);
        float2 slope=float2(dot(d.xy,axis),d.z)/max(.21,abs(dot(d,n)));
        // The same view-dependent rooms as the Gherkin and 20 Fenchurch
        // Street, with glazing and occupancy specific to each elevation.
        bool ground=p.z<foot;
        float2 panel=float2(homes?1.491:steel?1.484:2.337,ground?foot:pitch);
        float2 uv=float2(along,ground?p.z:p.z-foot)/panel;
        if(ground) uv.y-=1.;
        Suite interior=rooms(uv+.099*slope/panel,slope,panel,fp,id,!homes,ground,l);
        float shade=hash(uv,id+3u);
        float transom=gridLine(uv.y,.044,fp/panel.y);
        float3 tint=steel?float3(.022,.062,.079):homes?float3(.036,.055,.073):float3(.039,.051,.056);
        float3 base=tint*(.79+.343*shade)+interior.daylight*(homes?.51:.415);
        float3 lit=interior.radiance*(.031+(homes?1.43:1.21)*l.dusk);
        float strip=slot(fract(uv.y),.798,.027,fp/panel.y);
        float active=step(.58,hash(float2(uv.x*.24,uv.y),id+21u));
        lit+=float3(1.,.75,.49)*l.dusk*strip*(ground?.159:homes?.016:.088*active);
        float glass=(steel?.47:.387)+.057*shade-.062*interior.blinds;
        Finish f={base*(1.-.46*transom),lit*(1.-.89*transom),glass*(1.-.63*transom),.104};
        return f;
    }
    // Pink-buff Doulton faience, moulded reveals and beaten copper.
    // Limit these finishes to the store and the Imperial Institute tower.
    if (id==58190u && (m==174 || m==171 || m==172)) {
        float2 q=p.xy-float2(-5491.,-1155.);
        float2 plan=float2(dot(q,float2(.66392,-.74781)),dot(q,float2(.74781,.66392)));
        float2 uv=abs(n.z)>.87 ? plan : float2(abs(dot(n.xy,float2(.66392,-.74781)))>.68 ? plan.y:plan.x,p.z);
        float row=uv.y/.346, unit=uv.x/.721+.5*fmod(floor(row),2.);
        float edge=max(gridLine(row,.019,fp*1.61),gridLine(unit,.011,fp*.89));
        float variation=hash(float2(floor(unit),floor(row)),31);
        float3 clay=m==174?float3(.627,.346,.205):m==171?float3(.798,.502,.31):float3(.824,.598,.424);
        clay*= (.813+.189*variation+.107*noise(uv*1.73))*(1.-.402*edge);
        float trace=1.-smoothstep(0.,1.9,abs(fract((p.z-1.022)/4.88)-.5)*4.88);
        Finish a={clay,clay*float3(1.,.575,.257)*(.036+.133*trace)*l.dusk,.029,.34};
        return a;
    }
    if ((id==60042u || id==58190u) && m==121) {
        float2 uv=p.xy+float2(.344,.94)*p.z;
        float row=uv.y/.431;
        float unit=uv.x/.614+.5*fmod(floor(row),2.);
        float seam=gridLine(row+.237*cos(unit*6.283185),.021,fp*1.43);
        float fleck=noise(.86*uv)+.15*noise(14.*uv);
        float3 metal=mix(float3(.038,.105,.102),float3(.178,.386,.315),smoothstep(.11,.95,fleck));
        Finish copper={metal*(1.-.37*seam),float3(0.),.085,.41};
        return copper;
    }
    if (id==60041u && m==229) {
        Finish ripple={float3(.199,.294,.308),float3(.041,.054,.071),.14,.21};
        return ripple;
    }
    if (id==60041u && m>=222 && m<=228) {
        float3 tint=m==222?float3(.93,.901,.801):m==223?float3(.39,.186,.67):
                    m==224?float3(.93,.386,.505):m==225?float3(.198,.338,.938):
                    m==226?float3(.062,.191,.044):m==227?float3(.769,.901,.943):float3(.112,.078,.046);
        float grain=.69+.56*noise(p.xy*8.11+p.z*5.42);
        Finish bed={tint*grain,tint*(m==227?.56:(m<226?.125:.0))*grain,.0,m==227?.18:.72};
        return bed;
    }

    // Painted concrete on the Stockwell shelter. Keep the poppies and
    // coloured ribbons matte even where their palette also serves shop glass.
    if (id==58897u && (m==188 || m==187 || m==216 || m==215 || m==217 ||
                       m==224 || m==185 || m==189 || m==184 || m==225 || m==213)) {
        float3 pigment=m==188?float3(.14,.327,.432):m==187?float3(.64,.525,.299):
            m==216?float3(.026,.233,.215):m==215?float3(.041,.12,.294):
            m==217?float3(.611,.243,.035):m==224?float3(.025,.181,.12):
            m==185?float3(.016,.069,.144):m==189?float3(.369,.069,.062):
            m==213?float3(.14,.343,.249):float3(.635,.028,.016);
        float2 q=p.xy+p.z*float2(.67,-.81);
        float grain=.88+.24*noise(q*1.71)+.21*(noise(q*19.3)-.5)*(1.-smoothstep(.008,.053,fp));
        Finish mural={pigment*grain,float3(0.),.004,.86};
        return mural;
    }
    if (m==87) {
        Finish enamel={float3(.186,.425,.536),float3(0.),.012,.34};
        return enamel;
    }
    if (m == 27 || m == 28 || (m == 209 && id>=59186u && id<=59189u) || m == 40 || (m >= 42 && m <= 49)) {
        float2 uv = p.xy + float2(.47,-.73)*p.z;
        float mottling = noise(uv * 4.28);
        float close = 1. - smoothstep(.011,.16,fp);
        float grit = close*(noise(uv * 33.)-.5);
        float3 albedo = float3(.057,.164,.036);
        if (m==27 || m==28) {
            float shine=.39+.53*mottling+.24*grit;
            Finish spray={float3(.61,.756,.766),float3(.6,.81,.93)*shine*(.47-.31*l.dusk),0.,.16};
            if(m==28) spray.albedo*=.45;
            return spray;
        }
        if(m==209) albedo=mix(float3(.18,.197,.122),float3(.55,.502,.38),smoothstep(.31,.7,mottling));
        if(m==40) albedo=float3(.415,.352,.244)*(.8+.37*noise(p.xy*.315)+.49*grit);
        if(m==43) albedo=float3(.842,.019,.041);
        if(m==44) albedo=float3(.99,.531,.037);
        if(m==45) albedo=float3(.92,.826,.67);
        if(m==46) albedo=float3(.307,.087,.611);
        if(m==47) albedo=float3(.103,.066,.038);
        if(m==48) albedo=float3(.034,.1,.029)*(.82+.29*n.z);
        if(m==49) albedo=float3(.184,.276,.094);
        if ((id>=56561u && id<=56569u) || id==60521u || id==60522u) {
            if (m==42 || m==48 || m==49) {
                // Overlapping leaves in the shaded centre of each plant.
                // Layer the two faces of each blade across its central vein.
                float2 axis=abs(n.z)>.62 ? p.xy : float2(abs(n.x)>.68?p.y:p.x,p.z);
                float2 at=axis*16.7+.39*float2(mottling,grit);
                float blade=.171+.263*mottling;
                for (uint j=0;j<2u;j++) {
                    float seed=hash(floor(at),119u);
                    float2 q=fract(at)-.5;
                    float2 side=normalize(float2(seed-.534,.399-abs(seed-.396)));
                    float2 v=float2(dot(side,q),dot(float2(-side.y,side.x),q));
                    float width=abs(v.y)*2.56+.56*abs(v.x);
                    float edge=saturate((.97-dot(v*1.76,v*1.76)-width*width)*8.);
                    float light=.31+.43*seed+.31*v.x+.14*smoothstep(-.014,.014,v.y);
                    blade=mix(blade,light+.12*(1.-smoothstep(.006,.026,abs(v.y))),edge);
                    at=float2(.69*at.x+.91*at.y,.91*at.x-.69*at.y)+8.255;
                }
                float scale=m==48?.835:(m==49?1.26:1.);
                blade=mix(.45,blade,1.-smoothstep(.008,.035,fp));
                albedo=scale*mix(float3(.011,.034,.007),float3(.151,.238,.051),blade*blade);
            }
            if (m>=43 && m<=46) {
                if (id==56567u) albedo=float3(.36,.115,.54);
                if (id==56568u) albedo=float3(.873,.29,.401);
                if (id==56569u) albedo=float3(.174,.321,.71);
                float blush=noise(p.xy*4.72+p.z*7.);
                float3 tint=m==46 && id!=56568u ? float3(.56,.38,.707) : float3(.908,.472,.381);
                albedo=mix(albedo,tint,.472*blush*blush);
                albedo*=.781+.395*saturate(.51+n.z*.5);
                albedo*=.737+.5*mottling+.316*grit;
                Finish petal={albedo,.047*albedo,0.,.82};
                return petal;
            }
        }
        albedo *= .737+.5*mottling+.316*grit;
        Finish planting={albedo,albedo*((m>=43 && m<=46) ? .113:.015),0.,.82};
        return planting;
    }
    if (m >= 104) return bankSurface(p,n,d,m,id,fp,l);
    Finish a = {float3(.25), float3(0), 0., .5};
    if (m==2 && (id==59201u || id==52800u)) {
        float ripple=noise(p.xy*float2(1.41,7.5))*.09+noise(p.xy*.75)*.13;
        a.albedo=float3(.034,.124,.132)*(.63+2.47*ripple);
        a.glass=.29+ripple;
        a.rough=.065;
        return a;
    }
    float v = rand(id);
    float x = abs(n.z) < .99 ? dot(p.xy, normalize(float2(-n.y, n.x))) : p.x;
    x += v * 45;
    bool hi = (m == 10 || m == 11 || m == 12 || m == 20 || m == 36);
    if (m == 16 || (m >= 70 && m <= 73))
        return axe(p, n, d, m, id, fp, l);
    if (m >= 75 && m <= 86) {
        float2 uv = float2(x, p.z);
        a.albedo = float3(.398, .369, .331);
        if (m == 75 || m == 80 || m == 84 || m == 83) {
            float2 block = uv * (m == 84 ? float2(1.53, 2.47) : float2(.833, 1.68));
            block.x += floor(block.y) * .49;
            float streak = noise(uv * float2(1.24, .058));
            float slab = hash(block, 413);
            float joint = max(gridLine(block.x, .012, fp * .58), gridLine(block.y, .018, fp * .92));
            float wear = (.61 + .21 * slab + .23 * streak + .137 * layers(uv * 1.64)) * (1. - .284 * joint);
            float3 stone = mix(float3(.498, .451, .373), float3(.642, .641, .594), v);
            if (m == 83)
                stone = float3(.139, .135, .116);
            if (m == 84)
                stone = id == uint(369135772 % 65521) ? float3(.697, .661, .581) : float3(.327, .294, .256);
            a.albedo = stone * wear;
            if (m == 84) {
                float height = id == uint(369135772 % 65521) ? 6.65 : 4.85;
                float2 bay = float2(x / 5.21, p.z / height);
                float2 f = fract(bay) - .5;
                float arch = length(float2(f.x, max(f.y - .144, 0.)));
                float glass = (1. - smoothstep(.119, .14 + fp * .04, arch)) * smoothstep(-.221, -.19, f.y);
                float trim = gridLine(bay.x - .5, .007, fp * .11) + gridLine(bay.y - .55, .01, fp * .11);
                a.albedo = mix(a.albedo, float3(.038, .048, .058), glass * (1. - .51 * saturate(trim)));
                a.emission = stone * float3(.46, .287, .125) * l.dusk *
                             (.39 + .51 * pow(.5 + .5 * sin(x * .644), 2.)) * exp(-abs(p.z - 4.) * .046);
            }
            if (m == 80 || m == 75) {
                a.emission = stone * float3(.273, .206, .141) * l.dusk * exp(-abs(p.z - 6.) * .065) *
                             (.33 + .62 * noise(p.xy * .14));
            }
        }
        if (m == 76) {
            a.albedo = float3(.93, .86, .76);
            a.emission = float3(3.82, 2.31, .96) * l.dusk;
        }
        if (m == 77) {
            a.albedo = float3(.192, .136, .072);
            a.glass = .19;
        }
        if (m == 78) {
            a.albedo = mix(float3(.033, .061, .062), float3(.135, .052, .046), v);
            a.glass = .113;
        }
        if (m == 79) {
            a.albedo = float3(.037, .068, .081);
            a.glass = .347;
            a.emission = l.dusk * float3(.011, .019, .021);
        }
        if (m == 81)
            a.albedo = float3(.024, .033, .036);
        if (m == 82)
            a.albedo = float3(.295, .155, .077) * (.69 + .48 * noise(uv * float2(1.34, 52.)));
        if (m == 85)
            a.albedo = float3(.227, .23, .248);
        if (m == 86) {
            float gap = gridLine(p.z * 6., .062, fp * 3.1);
            a.albedo = float3(.124, .138, .154) * (.45 + .81 * v) + .154 * gap;
        }
        return a;
    }

    if (m >= 93 && m <= 95) {
        float2 roof = p.xy;
        float2 bars = roof * float2(.762, 1.363);
        float rib = max(gridLine(bars.x, .021, fp * .436), gridLine(bars.y, .028, fp * .629));
        float panel = hash(bars, id);
        a.albedo = mix(float3(.023, .041, .064) * (.49 + .63 * panel), float3(.29, .292, .29), rib);
        a.glass = (1. - rib * .94) * (m == 93 ? .35 : .249);
        if (m == 93)
            a.emission = l.dusk * float3(.076, .049, .024) * (1. - rib) * (.21 + panel);
        if (m == 95) {
            float grill = gridLine(x * 8.6, .134, fp * 4.43);
            a.albedo = float3(.056, .065, .069) + .129 * grill;
            a.glass = .051;
        }
        return a;
    }
    if (m == 90 || m == 91) {
        float2 q = p.xy + float2(251., 359.);
        float u = dot(q, float2(.21473, .97670));
        float v = dot(q, float2(.97670, -.21473));
        float piers = min(abs(u - 96.25), abs(u - 192.5));
        float edge = abs(v) - 15.35;
        float wear = .72 + .27 * noise(float2(u, p.z) * 1.46) + .087 * noise(p.xy * 12.) -
                     .11 * gridLine(u * .237, .016, fp * .171);
        a.albedo = float3(.431, .411, .39) * wear;
        float key = exp(-abs(p.z - 1.41) * 1.5);
        float face = m == 91 ? .17 + .413 * exp(-abs(p.z + 1.18) * .256) : .082 + .69 * key;
        float3 peach = mix(float3(1., .118, .09), float3(1., .525, .159), .5 + .5 * cos(u * .041 - .94));
        a.emission = l.dusk * face * wear * peach * (.35 + .65 * smoothstep(-3.4, 0., edge)) *
                     (.41 + .59 * exp(-piers * .061));
        return a;
    }
    if (m == 92) {
        float seat = gridLine(x * .805, .086, fp * .405);
        float rail = gridLine(p.z * 1.24, .037, fp * .59);
        a.albedo = float3(.022, .042, .059) + float3(.182, .123, .037) * seat;
        a.emission = l.dusk * float3(.52, .418, .272) * (.54 + .23 * rail) * (1. - seat * .77);
        a.glass = .366;
        return a;
    }
    if (m == 89) {
        a.albedo = float3(.76, .65, .52);
        a.emission = float3(6.21, 3.78, 1.36) * l.dusk;
        return a;
    }
    if (m >= 62 && m <= 68) {
        float2 v = p.xy - float2(221., -376.8);
        float u = dot(v, float2(.957957, -.286910));
        float t = dot(v, float2(.286910, .957957));
        float z = p.z;
        float along = abs(dot(n.xy, float2(.287, .958))) > .44 ? u : t;
        float3 pale = float3(.568, .615, .64);
        float3 grey = float3(.244, .317, .357);
        float3 teal = float3(.083, .161, .183);
        float slant = u + z * 1.72;
        float3 paint = mix(grey, teal, step(1.4, z + u * .108));
        paint = mix(paint, pale, step(.0, z + .121 * u + .75) * step(slant, 37.));
        paint = mix(paint, grey, step(-21., slant) * step(slant, 14.));
        paint = mix(paint, teal, step(-82., u - z * .65) * step(u - z * .65, -58.));
        paint = mix(paint, pale, step(-.22, z + .082 * u) * step(u, 4.));
        paint = mix(paint, grey, step(12., u - z * 2.6) * step(u - z * 2.6, 33.));
        paint = mix(paint, pale, step(41., u - z * 3.15) * step(u - z * 3.15, 70.));
        float2 st = float2(along, z);
        float grain = noise(st * float2(14., 1.7));
        float2 plank = st * float2(.163, .745);
        plank.x += floor(plank.y) * .52;
        float join = max(gridLine(plank.x, .004, fp * .093), gridLine(plank.y, .011, fp * .41));
        float seam = gridLine(z * .745 - .027, .005, fp * .44);
        float weld = hash(plank, 132);
        float sheer = clamp((-u - 50.) * .046 + .95, .7, 3.3);
        if (m == 63) {
            float salt = smoothstep(-5.77, -4.57, z + .094 * grain);
            float hole = length(float2((fract(u / 1.77) - .5) * 1.77, z + .81 - .61 * (sheer - 1.)));
            float streak = exp(-46. * abs(fract(u / 1.77) - .5)) * smoothstep(-4., -.68, z) * step(z, -.83);
            paint *= mix(.14, 1., salt);
            paint = mix(paint, float3(.058, .033, .022), .355 * streak);
            paint = mix(paint, float3(.038, .037, .029), .69 * exp(-abs(z + 4.76 + .07 * grain) * 5.));
            paint *= 1. - .93 * (1. - smoothstep(.124, .157 + fp * .38, hole)) * (1. - smoothstep(.25, .72, fp));
            paint *= 1. - .18 * gridLine((hole - .18), .013, fp * .44) * (1. - smoothstep(.23, .31, hole));
        }
        if (m == 62) {
            float3 fleck = mix(grey, pale, step(.8, noise(st * .14)));
            paint = mix(paint, fleck, .57 + .25 * step(13., z));
            if (z > 18.)
                paint = mix(grey, pale, .78);
            if (n.z > .64)
                paint = grey * .59;
        }
        if (m == 64) {
            float2 board = float2(u * .205 + hash(float2(t * 5., 0), 412), t * 5.);
            paint = float3(.356, .292, .189) * (.73 + .44 * hash(board, 211));
            paint *= 1. - .44 * max(gridLine(board.y, .042, fp * 2.), gridLine(board.x, .007, fp * .153));
            paint *= .49 + .51 * smoothstep(3.6, 5.1, length(float2(min(abs(u + 65.), abs(u - 63.)), t)));
            join = seam = 0.;
        }
        if (m == 65)
            paint = mix(float3(.014, .023, .028), float3(.094, .056, .031),
                        exp(-abs(z + 5.45 + .082 * noise(v)) * 2.5));
        if (m == 66)
            paint = pale;
        if (m == 67) {
            float edge = gridLine(along * 1.28, .054, fp * .71);
            paint = float3(.018, .042, .05) + .188 * edge;
            a.glass = .415 * (1. - edge);
            a.emission = l.dusk * float3(.72, .433, .17) *
                         (.023 + .474 * step(.56, hash(float2(along * .413, z * .38), 433))) * (1. - edge);
        }
        if (m == 68)
            paint = float3(.62, .305, .059);
        a.albedo = paint * (.627 + .142 * grain + .181 * weld + .22 * noise(v * 1.44 + z)) *
                   (1. - .462 * join + .168 * seam);
        if (l.dusk > .5) {
            float offset = 11. * (fract((u + 48.5) / 11.) - .5);
            float3 dist = float3(offset, abs(t) - 7.47, z - 2.95);
            float pool = step(-48., u) * step(u, 38.) * max(0., -dist.z + .37) / (1. + dot(dist, dist) * .807);
            float high = .041 * exp(-abs(z - 10.) * .146) * (.7 + .6 * noise(v * .18));
            a.emission += a.albedo * (float3(2.37, 1.24, .44) * pool * exp(-abs(dist.y) * .35) +
                                      float3(.68, .82, 1.) * high);
        }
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
            a.emission = l.dusk * float3(.009, .011, .013) * (.68 + .32 * noise(q * .12));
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
            // Transparent Sky Garden below an unlit barrel roof. Only the
            // occupied terrace level catches local light, behind the screen.
            float terrace = exp(-abs(p.z-139.6)*1.17) * (1.-smoothstep(.3,.86,abs(n.z)));
            float occupied = smoothstep(.55,.91,hash(float2(floor(pane/4.),front),308));
            a.emission = l.dusk * (1.-divider) * (float3(.003,.005,.008)
                        + float3(.085,.071,.05) * terrace * occupied * (.3+.7*blind));
            return a;
        }
        float frame = max(mullion, floorEdge);
        float dark = smoothstep(.37, .94, abs(dot(n.xy, float2(.9864, -.16425))));
        float3 cladding = mix(float3(.017, .036, .046), float3(.073, .095, .119), .52 * blind + .35 * r);
        a.albedo = mix(cladding, mix(float3(.085, .115, .132), float3(.29, .327, .368), mullion), frame);
        float curtain = (1. - smoothstep(-.032, .032, fract(v) - (.15 + .67 * r))) * smoothstep(.51, .57, blind);
        a.albedo += slat * .014 + dark * .018 + curtain * float3(.053, .048, .04);
        a.glass = (.427 + .051 * r + .025 * blind) * (1. - frame * .84) * (1. - .16 * slat);
        if (l.dusk > .5) {
            float2 slope = float2(dot(d.xy, float2(-n.y, n.x)), d.z) / max(.24, abs(dot(d, n)));
            Suite office = rooms(float2(u, v), slope, float2(1.34, 4.01), fp, 303, true, false, l);
            float bank = hash(float2(floor(v),floor(pane/22.)),304);
            float3 light = mix(office.radiance, dot(office.radiance,float3(.24,.62,.14))*float3(.81,.96,1.),.52);
            a.emission = (1. - frame) * light * (.96 + .34 * blind) * mix(.25,1.,smoothstep(.08,.25,bank));
            a.emission += float3(.021, .026, .039) * (1. - frame) * (.34 + .24 * r);
        }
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
        if (!hi)
            return frontage(p, n, d, m, id, x, fp, l, face);
        if ((id == 8439 || id == 62490) && p.x > 41. && p.x < 149. && p.y > 391. && p.y < 542.)
            return bishopsgate(p,n,d,id,x,fp,l);
        float pitch = id == 101 ? 3.53 : 4.06;
        if (m == 20)
            pitch = 5.8;
        float width = id == 101 ? 1.52 : 1.47;
        float2 u = float2(x / width, (p.z - .3) / pitch);
        float2 f = fract(u);
        float fr = fp / width, fl = fp / pitch;
        float r = hash(u, id), r2 = hash(floor(u) / float2(4, 1), id);
        float y = saturate(1. - fp * .28);
        float vertical = gridLine(u.x, .029, fr * .58);
        float slab = gridLine(u.y, .037, fl * .55);
        float frame = max(vertical, slab);
        float3 steel = mix(float3(.065, .084, .094), float3(.56, .585, .61), v);
        float band = gridLine(u.y - .112, .079, fl * .52);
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
        float3 wall = steel;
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
        pane += y * (.10 * blind + .021 * step(.74, room.y) + .012 * step(.79, room.x)) * float3(1, .9, .73);
        float3 litColor = mix(float3(1, .438, .096), float3(.98, .865, .63), rand(id + uint(p.z / pitch)));
        a.emission = litColor * (1. - frame) * (.28 * mix(.006, lit, y) + strip * y * .095);
        if (l.dusk > .5) {
            float2 slope = float2(dot(d.xy, float2(-n.y, n.x)), d.z) * depth;
            Suite opt = rooms(u, slope, float2(width, pitch), fp, id, true, m == 20 || p.z < 4.6, l);
            a.emission = (1. - frame) * (1. - band * .82) * opt.radiance;
            if (id == 404 || id == 505 || id == 32039) {
                float storey = floor(u.y);
                float level = hash(float2(storey, 8.), id);
                float interior = hash(float2(floor(u.x / 5.), storey), id + 219);
                float perimeter = gridLine(u.y - .76, .038, fl * .561);
                float rim =
                    .004 + (.058 + .192 * perimeter) * smoothstep(.44, .74, level) * (.29 + .71 * interior);
                float3 office =
                    mix(float3(.673, .818, 1.), float3(1., .891, .653), hash(float2(storey, 81.), id));
                a.emission += (1. - frame) * office * rim;
                if (id == 404)
                    a.emission += float3(.046, .136, .374) * exp(-abs(p.z - 208.) * .52);
            }
            if (id == 101 && p.z > 148.) {
                float hotel = step(p.z, 213.);
                a.emission *= mix(float3(.94), float3(1.22, .785, .461), hotel);
                float rim = exp(-abs(p.z - 229.) * .48) + .51 * exp(-abs(p.z - 153.) * .41);
                a.emission += float3(.43, .324, .202) * rim * (1. - frame) * (.54 + .46 * r);
            }
        }
        if (id == 101 && p.z > 244.) {
            float beacon = exp(-abs(p.z - 246.) * .27);
            a.emission = l.dusk * float3(.57, .77, 1.) * (.029 + .235 * beacon + .15 * frame) * (.48 + .52 * r);
        }
        float glass = m == 11 ? .205 : .295;
        if (id == 101)
            glass = .435 + variation * .105;
        if (m == 12)
            glass = id == 881 ? .155 : .67;
        a.glass = glass * (1 - .88 * frame) * (1. - .39 * band) * (.89 + .19 * variation);
        a.albedo = mix(pane * (1. - .55 * band), wall, frame);
        a.rough = .055;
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
    // Share the residential ground texture across the open side of each
    // front lawn. Its opposite side ends at a low dividing wall.
    if (m==2 && (id==59615u || (id>=56800u && id<57500u))) {
        float wear=noise(p.xy*.41);
        float lawn=noise(p.xy*.057)+.21*wear;
        float3 yard=mix(float3(.238,.218,.186),float3(.092,.159,.055),smoothstep(.36,.72,lawn));
        if (id!=59615u) {
            // frontyards.tile emits ABC and ACD. The shorter edge out of A
            // identifies the triangle, so both use the same width direction.
            float2 ab=face.b.xy-face.a.xy, ac=face.c.xy-face.a.xy;
            float2 width=dot(ab,ab)<dot(ac,ac) ? ab : ab-ac;
            float across=dot(p.xy-face.a.xy,normalize(width));
            float3 turf=mix(float3(.065,.134,.041),float3(.160,.228,.065),wear);
            yard=mix(yard,turf,smoothstep(.025,.53,across));
        }
        float grain=.83+.31*noise(p.xy*4.3);
        if (fp<.06) {
            float2 blades=float2(dot(p.xy,float2(36.,19.)),dot(p.xy,float2(-11.,24.)));
            grain+=.56*(noise(blades)-.5)*(1.-smoothstep(.009,.06,fp));
        }
        return Finish{yard*grain,float3(0.),.003,.72};
    }
    if (m == 2) {
        float2 uv=p.xy;
        float coarse=noise(uv*.019);
        float fine=1.-smoothstep(.015,.21,fp);
        float lawn=sin(dot(uv,float2(.214,.625))+.2*coarse);
        float3 grass=mix(float3(.047,.107,.035),float3(.228,.284,.081),smoothstep(.16,.84,coarse));
        float cut=.89+.23*noise(uv*.34)+.052*lawn;
        float grain=fine*(.57*(noise(uv*28.)-.5)+.27*(noise(uv*8.)-.5));
        a.albedo=grass*(cut+grain);
    }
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
        float service = gridLine(p.x * .066, .041, fp * .041) * smoothstep(.56, .81, noise(p.xy * .01));
        float tar = gridLine((p.y + p.x * .074) * .22, .022, fp * .12);
        a.albedo *= 1. + .39 * service - .18 * tar;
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
    if (l.dusk < .5 || pos.z > 48.)
        return 0.;
    float4 map = lampMap(pos.xy + 1.38 * n.xy,l);
    float3 sodium = float3(1., .477, .181);
    float3 neutral = float3(1., .748, .476);
    float3 warm = mix(sodium, neutral, noise(pos.xy * .029));
    float fall = exp(-.184 * abs(pos.z - 2.));
    float wall = exp(-.098 * max(0., pos.z - 2.1));
    float lo = .76 + .39 * saturate(n.z);
    float3 spill = map.x * map.x * warm * .79 * fall + map.z * float3(.81, .526, .284) * fall;
    float3 surface = albedo * lo;
    return (surface + .024) * spill + wall * (map.y + .26 * map.z) * float3(.425, .258, .148) * (surface + .022);
}
// High leaf tags are reserved for compact trees. Reconstruct a common
// coordinate across each quad and break its silhouette into smaller sprays.
__attribute__((noinline)) float3 crownInfo(Face f,float2 uv,float fp,thread const Day &l) {
    constexpr sampler leaf(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
    uint tag=uint(f.b.w)-65521u;
    float2 st=(tag&1u)?float2(uv.x,uv.x+uv.y):float2(uv.x+uv.y,uv.y);
    float2 q=2.*st-1.;
    float r2=dot(q,q);
    if(r2>1.11) return float3(0.);
    float3 c=(tag&1u)?f.b.xyz:f.c.xyz;
    float scale=max(1.,length(c-f.a.xyz));
    float2 twist=float2(.878*q.x+.477*q.y,.878*q.y-.477*q.x);
    float2 coord=twist*scale*float2(.752,.368)+float2(float(tag/2u)*.314,.376);
    float2 z=abs(fract(.5*coord)-.5);
    // Use the branching sides of the leaf atlas, avoiding a repeated
    // vertical stem through the crown when several sprays meet.
    float2 lobes=float2(.523,.42)+z*float2(.372,.91);
    float2 cell=float2(float((tag>>1)&1u),float((tag>>2)&1u));
    float lod=clamp(log2(max(.68,fp*154.)),0.,7.);
    float3 m=l.leaves.sample(leaf,(cell+lobes)*.5,level(lod)).rgb;
    float broad=noise(q*4.71+floor(f.a.xy));
    float density=.489+.603*(broad-.49)+.846*(m.y-.49)+.26*(m.z-.51);
    density-=.314*smoothstep(.24,.87,-q.y);
    float coverage=m.x*smoothstep(-.073,.153,density+.17-r2);
    float2 pigment=m.yz/max(m.x,.001);
    pigment.x*=.78+.38*broad;
    if(tag<8u && q.y<-.23) {
        // Each lower section meets the trunk at y=-.848. Trace two
        // tapering branches into the leaves, in the same coverage mask.
        float height=q.y+.848;
        float distance=abs(abs(q.x+.083*height)-height*.731);
        float wood=(1.-smoothstep(.013,.032,distance+.023*height))*smoothstep(-.042,.01,height);
        wood*=1.-smoothstep(.412,.61,height);
        coverage=max(coverage,wood);
        pigment=mix(pigment,float2(.13,.046),wood);
    }
    return float3(coverage,pigment*coverage);
}
// Each crown is built from triangular sprays. Their face normals are
// unrelated to the amount of open sky above the canopy. Recover the actual
// crown radius from the packed geometry, rejecting recycled IDs elsewhere.
inline float4 cityCrown(Face f, thread const Day &l) {
    if (any(abs(f.a.xy-float2(128.,320.))>318.)) return 0.;
    float4 crown=l.crowns[uint(f.b.w)/48u];
    float3 delta=f.a.xyz-crown.xyz;
    return dot(delta,delta)<4.84*crown.w*crown.w ? crown : float4(0.);
}
inline float3 leafInfo(Face f, float2 uv, float fp, thread const Day &l) {
    if (f.b.w>=65521.) return crownInfo(f,uv,fp,l);
    constexpr sampler leaf(coord::normalized, address::clamp_to_edge, filter::linear, mip_filter::linear);
    uint k = uint(f.b.w) % 4;
    float2 cell = float2(float(k % 2), float(k / 2));
    float2 st = float2(.5 + .5 * (uv.y - uv.x), uv.x + uv.y);
    float base = max(.5, distance(f.b.xyz, f.c.xyz));
    float lod = clamp(log2(max(.1, 442. * fp / base)), 0., 6.);
    float2 site=(cell + clamp(st, .014, .986)) * .5;
    if (f.a.z<23. && all(abs(f.a.xy-float2(128.,320.))<310.)) {
        // Keep gaps between sprays as they shrink. Rescale coverage in the
        // same proportion as the colour so the tip never darkens on a mip.
        float4 atlas=l.planes.sample(leaf,site,level(lod));
        float weight=1.25+.41*smoothstep(.6,4.5,lod);
        return float3(atlas.r,atlas.g*(.62+.51*atlas.a/max(.001,atlas.r)),atlas.b)*weight;
    }
    return l.leaves.sample(leaf, site, level(lod)).rgb;
}
inline auto visibleHit(float3 pos, float3 dir, float from, float until, float cone, World world,
                       FaceTable faces, thread const Day &l) {
    intersector<triangle_data> is;
    is.assume_geometry_type(geometry_type::triangle);
    auto hit = is.intersect(ray(pos, dir, from, until), world);
    for (int i = 0; i < 10; i++) {
        if (hit.type == intersection_type::none)
            break;
        // Reject opaque hits before fetching vertices and wall metadata.
        if ((faces.attributes[hit.primitive_id]&255u)!=41u)
            break;
        Face a = faces[hit.primitive_id];
        float3 leaf = leafInfo(a, hit.triangle_barycentric_coord, max(.001, hit.distance * cone), l);
        float limit = .341 + .131 * rand(hit.primitive_id);
        if (a.b.w>=65521.) {
            float incidence=abs(dot(norm(a,dir),dir));
            leaf.x-=(1.-smoothstep(.108,.654,incidence))*(1.163-.458*leaf.y);
        }
        // The carrier becomes a long, thin streak edge on. Feather that
        // part away, while keeping the same coverage for head-on sprays.
        else if (a.a.z<23. && all(abs(a.a.xy-float2(128.,320.))<310.)) {
            float incidence=abs(dot(norm(a,dir),dir));
            leaf.x*=smoothstep(.077,.314,incidence);
        }
        if (leaf.x > limit)
            break;
        hit = is.intersect(ray(pos, dir, hit.distance + .0014, until), world);
    }
    return hit;
}
__attribute__((noinline)) float3 planeLeaf(Face leaf, float2 uv, float3 p, float fp, thread const Day &l) {
    float3 mask = leafInfo(leaf, uv, fp, l);
    float2 pigment = mask.yz / max(mask.x, .001);
    float4 clump=cityCrown(leaf,l);
    if (clump.w>0.) {
        float tree=rand(uint(leaf.b.w)/48);
        float3 q=(p-clump.xyz)/clump.w;
        float bud=noise(p.xy*1.93+p.z*.87);
        float high=saturate(.42+.44*q.z+.31*(bud-.5));
        float3 tone=mix(float3(.021,.056,.032),float3(.056,.133,.042),tree);
        float3 blade=mix(tone,float3(.176,.252,.066),saturate(.66*high+.39*bud));
        float3 wood=float3(.132,.083,.039);
        return mix(wood,blade*(.28+.99*pigment.x),smoothstep(.09,.39,pigment.y));
    }
    float tree = leaf.b.w>=65521. ? hash(floor(leaf.a.xy*.127),71u) : rand(uint(leaf.b.w)/48);
    float3 yellow = mix(float3(.097, .184, .027), float3(.239, .288, .058), tree);
    float branch = layers(p.xy * 1.18 + p.z * .63);
    float up = smoothstep(3., 9.4, p.z);
    yellow *= (.48 + .84 * branch) * (.52 + .62 * up);
    float3 foliage = mix(float3(.018, .045, .011), yellow, pow(pigment.x, 1.6));
    if (p.z > 23. && p.z < 36. && all(abs(p.xy - float2(-189., 585.)) < float2(27., 46.)))
        foliage *= float3(.51, .67, .92) * (.77 + .41 * rand(uint(leaf.b.w)));
    return mix(float3(.052, .036, .017), foliage, smoothstep(.09, .28, pigment.y)) * (.69 + .72 * pigment.y);
}

inline float3 bounce(float3 p, float3 d, World world, FaceTable faces, thread const Day &l, float fp) {
    auto hit = visibleHit(p, d, .025, 4000., .001, world, faces, l);
    if (hit.type == intersection_type::none) {
        if (d.z < -.03 && p.z > 0 && abs((p - d * p.z / d.z).y + 265) < 140)
            return mix(float3(.22, .25, .26), float3(.015, .029, .052), l.dusk);
        return beyond(p, d, l, true);
    }
    Face b = faces[hit.primitive_id];
    float3 N = norm(b, d);
    float3 pos = p + d * hit.distance;
    int mat = int(b.a.w);
    float size = fp + .001 * hit.distance;
    Finish k = mat >= 96 && mat <= 103
                   ? court(pos, N, d, mat, courtStrip(b, hit.triangle_barycentric_coord), size, l)
                   : building(b, pos, N, d, mat, uint(b.b.w), size, l);
    // Through plate glass the secondary ray hits real cabinets, merchandise
    // and fittings. Enclosed surfaces receive local light instead of the sun.
    if (onPraed(uint(b.b.w),pos) && mat>=200 && mat<240 && pos.z<3.245 && praedAxes(pos).x>.055) {
        float2 uv=praedAxes(pos);
        float edge=smoothstep(.25,.653,pos.z);
        float3 diffuse=k.albedo*l.fill*(.22+.28*edge)*exp(-.36*uv.x);
        float3 spot=normalize(float3(-.34,.25,.881));
        float dist=min(1.39,max(.1,(3.18-pos.z)/spot.z));
        float cover=shade(world,pos+.008*N,spot,dist) ? .419 : 1.;
        return diffuse+(mat==211?1.:cover)*k.emission;
    }
    if (int(b.a.w) == 41)
        k.albedo = planeLeaf(b, hit.triangle_barycentric_coord, pos, fp, l);
    float3 c = k.albedo * (l.fill * (.58 + .31 * N.z) + l.beam * saturate(dot(N, l.sun)) * .82) + k.emission;
    c += k.glass * l.sky * .67 + practical(pos, N, k.albedo, l);
    return haze(c, hit.distance, d, l);
}

inline float3 city(float3 eye, float3 d, World world, FaceTable faces, thread const Day &l, float cone,
                   thread float &t, device const Shop *windows, device const CourseField &courses,
                   texture2d_array<float> displays, texture2d<float> aggregate, texture3d<float> streetLight, float4 jitter) {
    auto hit = visibleHit(eye, d, .085, 23500., cone, world, faces, l);
    t = hit.type == intersection_type::none ? 26000. : hit.distance;
    float water = (-5.68 - eye.z) / min(d.z, -.0001);
    float3 p = eye + d * water;
    float4 bank = l.relief.sample(groundSampler, atlasUV(p.xy));
    bool cut = abs(p.x) > 1389. && abs(p.x) < 2360.;
    bool continuation =
        cut && ((bank.x < .006 && bank.w > .03) ||
                (abs(p.x) < 1462. && abs(p.y + (p.x > 0. ? 723. : 55.)) < (p.x > 0. ? 117. : 92.)));
    if (water > 0 && water < t && d.z < 0. &&
        (continuation || (hit.type != intersection_type::none && int(faces[hit.primitive_id].b.w) == 59499) || (p.x < -1389. && p.x > -7490. && p.y < 784. && p.y > -1660.) || (abs(p.x) < 1392. && p.y < 1446. && p.y > -1436.))) {
        t = water;
        float2 s = p.xy * float2(.31, .832);
        s += float2(noise(p.xy * .168), noise(p.xy * .22 + 42.)) * .967;
        float2 chop = float2(p.x * .613 + p.y * .793, p.y * .613 - p.x * .793) * float2(.758, 3.41);
        float2 fine = float2(noise(chop), noise(chop.yx + 91.)) - .5;
        float2 delta = p.xy - float2(221., -376.8);
        float2 local = abs(float2(dot(delta, float2(.958, -.287)), dot(delta, float2(.287, .958))));
        float halfBeam = 9.24 - 8.91 * pow(saturate(local.x / 90.), delta.x < 0. ? 2.58 : 6.5);
        float edge = length(float2(max(0., local.x - 90.), max(0., local.y - halfBeam)));
        float contact = exp(-.51 * edge);
        float2 h =
            float2(noise(s), noise(s * 1.29 + 31.)) + float2(noise(s * 2.2 + 19.), noise(s * 3.1)) * .58 - .79;
        h += fine * .69 * (1. - smoothstep(.14, .89, t * cone));
        h *= .79 + .41 * noise(p.xy * .106);
        h += contact * float2(.58 * sin(edge * 4. + p.x), .27 * sin(edge * 5. + p.y * .67));
        float3 n = normalize(float3(h * float2(.052, .079), 1.));
        float3 ref = reflect(d, n);
        float f = .063 + .65 * pow(1. - saturate(dot(n, -d)), 4.);
        float3 c = bounce(p, ref, world, faces, l, t * cone * .87);
        c = clamp(c * mix(float3(.72, .722, .6), float3(.86, .913, .99), l.dusk), .046 - .045 * l.dusk,
                  .70 + 1.65 * l.dusk);
        if (l.dusk > .5) {
            float2 along = normalize(d.xy + float2(.00001));
            float2 perpendicular = float2(-along.y, along.x);
            float2 path = p.xy + d.xy * 9.88 / max(.028, -d.z);

            float wave = noise(p.xy * float2(.638, 2.48));
            float bias = .82 * noise(p.xy * .62) + .18 * wave;
            float2 skew = perpendicular * (bias - .5) * 3.29;
            float streak = 0.;
            float strongest = 0.;
            for (int j = -3; j <= 3; j++) {
                float2 test = mix(p.xy, path, 1. + .146 * j + .103 * h.y) + skew;
                float power = lanterns(test, l);
                float key = power * power * (1. - .179 * abs(float(j)));
                streak += key * .19;
                strongest = max(strongest, key);
            }
            float ridge = pow(saturate(.19 + wave * .875 + .27 * h.x), 3.2);
            float3 gold = mix(float3(1., .393, .141), float3(.857, .741, .49), smoothstep(.39, .82, bias));
            c += gold * (streak + .315 * strongest) * (.024 + 1.98 * ridge);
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
    // Apply the same roughness and Fresnel falloff on either side of the tile edge.
    if (m == 3 || m == 4 || m == 8) m = m==3 ? 104 : m==4 ? 107 : 108;
    uint id = uint(a.b.w);
    p = eye + d * t;

    float nv = saturate(dot(-d, N));
    float fp = t * cone / max(.51, nv);
    bool isCourt = m >= 96 && m <= 103;
    float3 strip = isCourt ? courtStrip(a, hit.triangle_barycentric_coord) : float3(0.);
    Finish f;
    // Turf and its chalk receive the same pool of light on evening visits.
    bool chalk = (m==107 && (id==51000u || id==51310u || id==51700u || id==51803u || id==52000u ||
                             id==54700u || id==55105u)) ||
                 (m==132 && (id==54904u || (id==51700u && p.z<.29)));
    if (chalk && abs(N.z)>.72) {
        float3 lime=float3(.77,.769,.698)*(.96+.075*noise(p.xy*25.));
        f = Finish{lime,lime*(.061+.325*l.dusk),.009,.63};
    } else if(m==88 && id>=26000u && id<48000u) {
        f = shopGlass(p,N,d,fp,id,windows[3016u+id-26000u],displays,l);
    } else if(m==120 && id>=62500u && id<65516u) {
        // The packed index closed a two-room gap at Fitzroy Square.
        // Preserve every later shop's old lighting and display pattern.
        uint seed = id < 63292u ? id : id+2u;
        f = shopGlass(p,N,d,fp,seed,windows[id-62500u],displays,l);
    } else if(m>=104 && m<=108 && id!=59200u && id!=65520u &&
              !(abs(p.x+6250.)<30. && abs(p.y-683.)<30.) && abs(N.z)>.72) {
        f = streetFinish(p,fp,nv,m,id,a,courses,aggregate,l);
    } else {
        f = isCourt ? court(p, N, d, m, strip, fp, l) : building(a, p, N, d, m, id, fp, l);
    }
    // Painted render, dry granite and cedar scatter the sky. Keep the
    // reflected scene on actual panes and the polished hardware.
    if (m==203 && id>=57131u && id<=57355u && abs(p.x+7900.)<90.)
        f.glass=.009;
    if (m==216 && id>=57131u && id<=57355u && abs(p.x+7900.)<90.) {
        // Patinated copper on the Grange lantern, without a light source.
        f.glass=.058;
        f.emission=float3(0.);
    }
    if (id>=56672u && id<=56692u && abs(p.x+8240.)<65.) {
        if (m==208 || m==186 || m==203) f.glass=.012;
        if ((m==175 || m==176) && p.z<.14) f.glass=.013;
    }
    if(m>=104 && m<=108 && abs(p.x+6250.)<30. && abs(p.y-683.)<30.)
        praedRoad(f,p,m,fp,l);
    float3 o = p + N * .021;
    // The finest changes in standing level are the overlapping layers of
    // one pavement. Cast upward from their common top instead of allowing
    // the next flag to cast an ink-black border on its neighbour.
    if (N.z>.99 && ((m==1 && id==59500u) || (m==2 && id==59003u)))
        o.z=max(o.z,.158);
    float lambert = saturate(dot(N, l.sun));
    float direct = 0.;
    if (l.dusk < .5 && (lambert > 0. || m == 41)) {
        // A finite solar disc, one stratified sample per existing shadow ray.
        // Coverage builds in the normal image history. No additional rays.
        float3 source=l.sun;
        float border=max(abs(p.x-128.),abs(p.y-320.));
        if (!movingView && border<320. && p.z<23. && t<245.) {
            float spin=.057*fract(52.982*fract(dot(jitter.xy,float2(.06711056,.00583715))));
            float angle=2.*PI*fract(spin+jitter.z);
            float2 penumbra=sqrt(fract(jitter.w+.029))*float2(cos(angle),sin(angle));
            float blend=(1.-smoothstep(286.,320.,border))*(1.-smoothstep(17.,23.,p.z))
                       *(1.-smoothstep(165.,245.,t));
            float3 tangent=normalize(float3(l.sun.y,-l.sun.x,0.));
            source=normalize(source+.00464*blend*(penumbra.x*tangent+penumbra.y*cross(l.sun,tangent)));
        }
        float lampVis;
        if (movingView && m==41 && border<310. && p.z<23.) {
            // On a moving leaf use one shadow test and treat the first
            // neighbouring spray as a translucent occluder.
            intersector<triangle_data> probe;
            probe.assume_geometry_type(geometry_type::triangle);
            auto neighbour=probe.intersect(ray(o,source,.012,1900.),world);
            lampVis=neighbour.type==intersection_type::none ? 1. :
                     ((faces.attributes[neighbour.primitive_id]&255u)==41u ? .08 : 0.);
        } else {
            lampVis=visibleHit(o,source,.012,1900.,.00092,world,faces,l).type==intersection_type::none ? 1. : 0.;
        }
        direct = lambert * lampVis;
        if (m == 41)
            direct =
                (.54 + .41 * abs(dot(l.sun, N)) + .49 * pow(saturate(dot(d, l.sun)), 3.)) * (.13 + .93 * lampVis);
    }
    float openness = .72 + .27 * N.z;
    float ao = .75 + .25 * smoothstep(0., 11., p.z);
    float3 bounceLight = 0.;
    float skyVis = 1.;
    // Retain primary rays, glass reflections and sunlight in motion. Reuse
    // the baked sky below and estimate diffuse visibility from orientation.
    // The four-direction contact pass runs at rest and in every photograph.
    if (movingView) {
        float elevation=saturate(p.z*.061);
        float ambient=.672+.158*N.z+.128*elevation;
        ao*=ambient;
        skyVis=.642+.358*ambient;
        bounceLight=float3(.174,.134,.1)*l.beam*(.101-.059*elevation)*saturate(l.sun.z);
    } else if (t < 1300. && m != 41 && m != 5) {
        bool home = dwellingWall(m, id);

        float3 axis = abs(N.z) > .9 ? float3(1., 0., 0.) : normalize(cross(N, float3(0., 0., 1.)));
        float3 side = cross(N, axis);
        intersector<triangle_data> proximity;
        proximity.assume_geometry_type(geometry_type::triangle);
        float visibility = 0.;
        float contact = 0.;
        for (int j = 0; j < 4; j++) {
            float a = 1.57 * float(j) + .329;
            float3 dir = normalize(N * .79 + axis * cos(a) + side * sin(a));
            // Fixed directions resolve the contact beneath a sill, but tracing
            // across the garden projects sharp copies of railings onto stucco.
            auto obstacle = proximity.intersect(ray(o, dir, .014, home ? .85 : 34.), world);
            if (home) {
                if (obstacle.type != intersection_type::none)
                    contact += .52 * (1. - smoothstep(0., .85, obstacle.distance));
                continue;
            }
            float v = obstacle.type == intersection_type::none ? 1. : smoothstep(.0, 17., obstacle.distance);
            visibility += .23 + .77 * v;
            if (obstacle.type != intersection_type::none)
                contact += exp(-obstacle.distance * 1.81);
            if (obstacle.type != intersection_type::none) {
                Face hitFace = faces[obstacle.primitive_id];
                float3 fn = norm(hitFace, dir);
                float3 nearby = o + dir * obstacle.distance;
                float3 warm = float3(.174, .134, .10) * (.43 + .57 * saturate(fn.z));
                if (l.dusk < .5 && dot(fn, l.sun) > 0.) {
                    float unblocked = shade(world, nearby + fn * .025, l.sun, 370.) ? .052 : 1.;
                    bounceLight += warm * unblocked * l.beam * max(0., dot(fn, l.sun));
                } else if (l.dusk > .5 && nearby.z < 26.) {
                    float3 source = practical(nearby, fn, float3(.272), l);
                    bounceLight += source * .32;
                }
            }
        }
        if (home) {
            // Estimate the wider street as a diffuse source. Ground bounce
            // falls with height as more of the sky becomes visible.
            float low = 1. - smoothstep(0., 12., p.z);
            visibility = 3.5 - low;
            bounceLight = float3(.174, .134, .10) * l.beam * saturate(l.sun.z) * (1.5 + .5 * low);
        }
        ao *= .23 + .77 * .25 * visibility;
        float seam = 1. - .208 * contact;
        ao *= seam;
        skyVis = (.55 + .45 * .25 * visibility) * seam;
        bounceLight *= .245;
    }
    if (m == 5) {
        ao = .81;
        openness = .87 + .115 * N.z;
        direct = .63 * direct + .13 + .14 * saturate(N.z);
    }
    if (m == 41) {
        f.albedo = planeLeaf(a, hit.triangle_barycentric_coord, p, fp, l);
        openness = .87 + .23 * N.z;
        ao *= .96;
        if (id>=65521u) {
            float3 centre=.5*(a.a.xyz+((id&1u)?a.c.xyz:a.b.xyz));
            if (id<65529u) centre.xy-=.424*((id&1u)?a.c.xy-a.b.xy:a.c.xy-a.a.xy);
            float3 outwards=normalize(p-centre+.13*N);
            float sky=saturate(.54+.6*outwards.z);
            float sun=saturate(dot(outwards,l.sun));
            direct=.16*direct+.576*sun+.154*sky;
            ao=.431+.569*ao;
            openness=.747+.34*sky;
        }
    }
    // Only the street layer uses the local transport field. Fade it into
    // the standard renderer at the boundary, above the trees and underground.
    float2 span=abs(p.xy-float2(128.,320.));
    if (max(span.x,span.y)<320. && p.z<23. && p.z>-.2) {
        constexpr sampler linearSky(coord::normalized,address::clamp_to_edge,filter::linear);
        float weight=(1.-smoothstep(286.,320.,max(span.x,span.y)))*(1.-smoothstep(17.,23.,p.z));
        float3 lookup=(p+N*.62+float3(192.,0.,.52))/float3(640.,640.,24.);
        float4 env=streetLight.sample(linearSky,lookup,level(0.));
        float noon=smoothstep(.25,.68,l.sun.z);
        float sunlit=mix(env.x,env.y,noon);
        float ambient=smoothstep(.0,.54,env.z);
        float cover=env.w;
        if (m==41) {
            float4 crown=cityCrown(a,l);
            if (crown.w>0.) {
                float3 q=(p-crown.xyz)/crown.w;
                float3 outward=normalize(q+.083*N);
                float edge=smoothstep(.41,1.14,length(q));
                float top=saturate(.56+.5*outward.z);
                float face=saturate(.51+.49*dot(outward,l.sun));
                float back=pow(saturate(dot(d,l.sun)),4.);
                float rim=edge*(.27+.73*face);
                float open=.38+.58*top+.21*edge+.46*rim+.32*ambient;
                ao=mix(ao, .65+.31*edge, weight);
                openness=mix(openness,open,weight);
                // Transmission is strongest through a backlit outer spray.
                // Shadowed leaves receive indirect light, never a second sun.
                // Soften the carrier triangle's flat normal across the whole
                // spray. Most of its local variation belongs to the blades.
                float passed=saturate((direct-.19)*1.48);
                float scatter=mix(direct,.13+.51*passed,.65)*(.38+.47*face+.24*top);
                direct=mix(direct,scatter,weight);
                bounceLight+=weight*l.beam*(float3(1.,1.,.54)*passed*back*rim*.52+
                    float3(.94,.93,.56)*sunlit*(.09+.35*rim));
            }
        } else if (m==69) {
            // Mottled, exfoliating London plane bark, with a dark, cool base.
            float2 uv=float2(dot(p.xy,float2(.74,.68)),p.z*.68);
            uv+=.058*float2(noise(p.yz*8.41),noise(p.xz*7.19));
            float plate=.67*noise(uv*6.74)+.33*noise(p.yz*float2(9.,5.5))+
                        .27*noise(uv*18.)+.143*noise(uv*47.)-.035;
            float3 bark=mix(float3(.070,.055,.035),float3(.192,.167,.114),smoothstep(.43,.49,plate));
            bark=mix(bark,float3(.366,.337,.236),smoothstep(.72,.78,plate));
            // Narrow vertical splits run through the darker, older plates.
            float grain=noise(uv*float2(89.,13.));
            float furrow=(1.-smoothstep(.18,.36,grain))*(1.-smoothstep(.4,.69,plate));
            bark*=(.84+.25*grain-.29*furrow)*(1.-.23*smoothstep(2.,5.,p.z));
            float fade=1.-smoothstep(.013,.13,fp);
            f.albedo=mix(f.albedo,bark*(.66+.34*smoothstep(.09,1.16,p.z)),weight*fade*.81);
            openness+=weight*.23;
        } else if (m==1 && N.z>.99 && fp<.134) {
            // Narrow dressed arrises, mineral inclusions and deposits in
            // the recessed mortar. Use the slab coordinates of the base pass.
            float2 stone=float2(p.x+.5*fmod(floor(p.y*1.51),2.),p.y*1.51);
            float2 seam=fract(stone);
            float2 signedEdge=(seam-step(.5,seam))*float2(1.,.66225);
            float joint=abs(signedEdge.x)<abs(signedEdge.y) ? signedEdge.x : signedEdge.y;
            float worn=noise(p.xy*4.7);
            float wear=1.-smoothstep(.003+min(fp,.012),.021,abs(joint));
            float arris=sign(joint)*wear;
            float fleck=noise(p.xy*85.);
            float shade=.92+.148*worn+.34*(fleck-.5)*(1.-smoothstep(.004,.021,fp));
            float grit=.17*wear*(worn-.76);
            float edgeFade=1.-smoothstep(.014,.048,fp);
            float3 mineral=mix(float3(.92,.95,1.02),float3(1.09,1.028,.947),hash(floor(stone),8u));
            f.albedo*=mix(float3(1.),mineral*(shade+grit+.26*arris),weight*edgeFade);
            bounceLight+=weight*float3(.013,.022,.028)*ambient*(1.-l.dusk)*(1.-nv);
        }
        if (m!=41 && f.glass<.29) {
            // Soft bounce from the sunlit façades across the street. Preserve
            // fine contact and direct-shadow detail from the live ray pass.
            float exposure=weight*ao*skyVis;
            float upward=saturate(.79+.28*N.z);
            float3 stone=float3(.33,.285,.226);
            float3 diffuse=l.beam*stone*sunlit*upward + l.fill*float3(.46,.51,.56)*ambient;
            bounceLight+=exposure*diffuse;
            openness*=1.-weight*cover*.31;
        }
    }
    if (m == 74) {
        float r = length(fract(p.xy) - .5);
        float grate = gridLine(r * 9., .23, fp * 4.) * (1. - gridLine(atan2(p.x, p.y) * 24., .042, fp * 8.));
        f.albedo = float3(.081, .068, .051) * (1. - .78 * grate);
        if (all(abs(p.xy-float2(128.,320.))<310.) && N.z>.995) {
            // Align the iron frame with the actual square pit, even when a
            // tree falls across a whole-metre grid line.
            float2 lo=min(a.a.xy,min(a.b.xy,a.c.xy)), hi=max(a.a.xy,max(a.b.xy,a.c.xy));
            float2 q=abs(p.xy-(lo+hi)*.5);
            float radius=length(q), border=max(q.x,q.y);
            float width=clamp(fp,.001,.035);
            float frame=smoothstep(.526-width,.526+width,border);
            float rib=1.-smoothstep(.009,.009+width,min(q.x,q.y));
            float2 grid=abs(fract(q*17.5)-.5);
            float slat=1.-smoothstep(.12,.12+width*10.,min(grid.x,grid.y));
            float metal=mix(slat,.48,smoothstep(.011,.042,fp));
            metal=max(metal,max(frame,rib))*smoothstep(.222-width,.222+width,radius);
            float lip=1.-smoothstep(.009,.009+width,abs(radius-.224));
            f.albedo=mix(float3(.029,.023,.019),float3(.184,.179,.156),max(metal,lip));
        }
    }
    if (m == 84 && p.x > 380. && p.y < 0.) {
        float flood = pow(.5 + .5 * cos(p.x * .412 + p.y * .267), 2.) * .835 + .207;
        f.emission += f.albedo * float3(1.95, 1.14, .449) * l.dusk * flood * exp(-abs(p.z - 6.) * .056);
    }
    if (m >= 53 && m <= 54) {
        f.emission *= min(1., ao * 1.12);
        if (l.dusk > .5 && shade(world, o, normalize(N * .4 + float3(0., 0., -1.)), 3.1))
            f.emission *= .27;
    }
    float3 c = f.albedo * (ao * l.fill * openness + direct * l.beam) + f.emission;
    if (l.dusk > .5 && p.z > 25. && N.z > .5) {
        c += f.albedo * float3(.012, .024, .048) * ao * (.54 + .63 * noise(p.xy * .089));
    }
    if (l.dusk > .5 && (m == 69 || m == 41)) {
        float2 local = p.xy - float2(289.5, 503.5);
        float plaza = exp(-abs(length(local) - 32.) * .165);
        c += f.albedo * float3(.36, .285, .134) * plaza * exp(-p.z * .092);
    }
    if (l.dusk > .5 && m == 18 && p.z < .04)
        c += float3(.043, .029, .013) * exp(-abs(p.z) * .35) * (.4 + .45 * noise(p.xy * .2));

    c += bounceLight * f.albedo;
    c += practical(p, N, f.albedo, l) * skyVis;
    if ((m == 1 || m == 2 || m == 104) && p.z < .2) {
        float contact = lampMap(p.xy,l).w;
        c *= 1. - .68 * contact;
        if (m == 1 && l.dusk > .5) {
            float2 shift = (noise(p.xy * float2(1.81, 3.4)) - .5) * float2(.074, .041);
            float3 reflected = reflect(d, normalize(float3(shift, 1.)));
            float2 intersection = p.xy + reflected.xy * min(33., 4.17 / max(.061, reflected.z));
            float glow = lanterns(intersection, l);
            c += pow(1. - nv, 3.) * (.36 + .49 * noise(p.xy * 9.)) * glow * glow * float3(.76, .489, .282);
        }
    }
    if (l.dusk > .5 && m == 104) {
        float3 road = reflect(d, normalize(N + float3(.046 * noise(p.xy * .81), .054 * noise(p.xy * .36), 0.)));
        float path = clamp(5. / max(.03, road.z), .7, 47.);
        float v = lanterns(p.xy + road.xy * path, l);
        c += float3(.195, .112, .047) * v * v * (.46 + .45 * noise(p.xy * 2.6)) * pow(1. - nv, 2.);
    }
    // Keep reflected architecture in windows and skip only weak rough specular while turning.
    if (f.glass > (!movingView ? .015 : .066)) {
        float3 n = N;
        if(m==2 && (id==59201u || id==52800u)) {
            float2 flow = p.xy * float2(1.36,5.2) + noise(p.xy*.34);
            float2 ripples = float2(noise(flow),noise(flow.yx+31.))-.5;
            ripples += .33*(float2(noise(flow*3.2),noise(flow*3.2-12.))-.5);
            n = normalize(N+float3(ripples * (.018+.038*(1.-smoothstep(.013,.33,fp))),0.));
        }
        if (m == 16) {
            float2 delta = p.xy - float2(289.5, 503.5);
            float h = saturate((p.z - 70.) / 110.);
            float slope = p.z < 70. ? -.10229 * (70. - p.z) / 70.
                                    : .25523 * (h * (1. - .063 * h * h * h) * rsqrt(max(.001, 1. - h * h)) +
                                                .189 * h * h * sqrt(max(.0, 1. - h * h)));
            float3 local = normalize(float3(normalize(delta), slope));
            if (dot(local, N) < 0.)
                local = -local;
            float tile = atan2(delta.y, delta.x) * 36. / PI;
            float2 unit = floor(float2(tile, id));
            float3 perturbed = N + float3(hash(unit), hash(unit - 9.), hash(unit + 33.)) * .006 - .003;
            n = normalize(mix(perturbed, local, .76));
        }
        float bx = abs(n.z) < .96 ? dot(p.xy, normalize(float2(-n.y, n.x))) : p.x;
        float2 cell = floor(float2(bx * .651, p.z * .272));
        n = normalize(n + float3(hash(cell), hash(cell + 725.), hash(cell - 13.)) * .003 - .0015);
        if (m == 50) {
            float2 module =
                floor(float2(dot(p.xy - float2(66., 144.), float2(.9864, -.16425)) / 1.33, (p.z - 9.54) / 4.01));
            n = normalize(n + .005 * float3(hash(module) - .5, 0., hash(module + 522.) - .5));
        }
        if ((m>=104 && m<=113) || m==234) {
            float2 wave=float2(noise(p.xy*2.37),noise(p.yx*2.58+24.))-.5;
            wave+=.297*(float2(noise(p.xy*39.),noise(p.yx*42.+1.))-.5)*(1.-smoothstep(.02,.14,fp));
            n=normalize(N+float3(wave*(m==104?.082:m==234?.089:.042),0.));
        }
        bool curvedGlass = m == 96 || m == 97;
        if (curvedGlass) {
            // Use the chord for ray origins and its continuous tangent for highlights.
            cell = floor(float2(strip.x, (p.z - 28.7) / 3.76));
            float angle = strip.y + (hash(cell, 873) - .5) * .0035;
            n = normalize(N + angle * float3(-N.y, N.x, 0.));
        }
        float3 ref = reflect(d, n);
        if (curvedGlass)
            ref = normalize(ref + N * max(0., .002 - dot(N, ref)));
        float3 mid = bounce(o, ref, world, faces, l, fp);
        if (id == 101 && m == 10) {
            float2 module = floor(float2(bx / 1.52, p.z / 3.53));
            mid *= .835 + .26 * hash(module, 42);
        }
        float3 tint = m == 13 ? float3(.96, .98, 1.) : float3(.69, .813, .926);
        if (m == 16)
            tint = float3(.523, .741, .824);
        if (m == 50)
            tint = float3(.508, .701, .819);
        if (m == 96)
            tint = float3(.713, .879, .953);
        float fres = f.glass + (.825 - f.glass) * pow(1. - nv, 4.);
        if (f.glass < .19)
            fres = min(fres, .28);
        if (m>=104 && m<=113) {
            // Isolated highlights on dry stone. Damp low spots retain the city at dusk.
            float wet=smoothstep(.03,.194,f.glass);
            fres*=mix(.12+.31*wet,.39+.49*wet,l.dusk);
            if(m==105 || m==106) fres*=.73;
            if(m==104 && p.x>=-740.) fres*=.49+.26*wet;
            if(p.x < -808. && p.y > 255. && p.y < 609.) fres *= .21 + .65 * wet;
        }
        if (m==234) fres *= .248 + .173*l.dusk + .12*noise(p.xy*1.3);
        c = mix(c, mid * tint, fres) + f.emission * fres;
        if (id == 101 && m == 10) {
            float sheen = smoothstep(.787, .998, dot(ref, normalize(float3(-.97, .31, .20))));
            c += float3(1.67, .825, .295) * sheen * smoothstep(.07, .49, f.glass) *
                 pow(saturate(p.z / 290.), .78) * (1. - l.dusk) * (.8 + .24 * hash(cell));
        }
        if (direct > 0)
            c += l.beam * pow(saturate(dot(ref, l.sun)), 1600.) * f.glass * 6.;
        if (m==221 && onPraed(id,p)) {
            float3 room=bounce(p+d*.007,d,world,faces,l,fp);
            float weight=(.783+.097*l.dusk)*(1.-pow(1.-nv,3.));
            c=mix(c,room*float3(.968,.996,.977),weight);
            c+=mid*(.152+.154*(1.-nv))*(1.-.41*l.dusk);
        }
        if (m == 131) {
            float3 inside=bounce(p + d*.011,d,world,faces,l,fp);
            c=mix(c,inside*float3(.705,.834,.89),.62*(1.-fres));
        }
        if (m == 101 && p.z < 3.25 && f.glass > .18) {
            float3 through = bounce(p + d * .009, d, world, faces, l, fp);
            c = mix(c, through * float3(.75,.903,.94), .68*(1.-fres));
        }
        if (id == 101 && p.z > 244. && m == 10) {
            float3 through = bounce(p + d * min(2.6, .52 / max(.1, nv)), d, world, faces, l, fp);
            c = mix(c, through, .54 * smoothstep(.01, .29, f.glass));
        }
    }
    return haze(c, t, d, l);
}
constexpr sampler linearFilter(coord::normalized, address::clamp_to_edge, filter::linear);
constant float3 obstructionLights[] = {
    float3(-140., -609., 290.65), float3(259., 361., 190.74),  float3(289.5, 503.5, 183.59),
    float3(152., 458.5, 219.1),   float3(129., 445., 224.67),  float3(176.8, 445.8, 224.67),
    float3(124.6, 510.6, 278.67), float3(77., 472.7, 278.67),  float3(63., 476.7, 278.67),
    float3(106.9, 445., 205.42),  float3(50.2, 445.6, 205.42), float3(233., 694., 230.5),
    float3(48., 580., 191.25),    float3(71., 148., 162.7),    float3(69.5, 339.7, 159.28),
    float3(-3769.82, 1278.65, 188.85)};
inline float3 redLights(float3 eye, float3 dir, float depth) {
    float glow = 0.;
    for (int j = 0; j < 16; j++) {
        float3 v = obstructionLights[j] - eye;
        float t = dot(dir, v);
        if (t < .15 || t > depth + .65)
            continue;
        float3 off = v - dir * t;
        float r2 = dot(off, off) / max(.049, t * t * 3.2e-7);
        if (r2 < 256.)
            glow += 3.75 * exp(-r2 * 1.76) + .094 * exp(-r2 * .107) + .015 * exp(-r2 * .018);
    }
    return float3(1., .013, .009) * glow;
}
inline float3 inspectMesh(float3 eye, float3 d, World world, FaceTable faces,
                          thread const Day &sun, float cone, thread float &t) {
    auto hit = visibleHit(eye, d, .085, 23500., cone, world, faces, sun);
    t = hit.type == intersection_type::none ? 26000. : hit.distance;
    float3 horizon = float3(.008, .025, .057) * (1. - .85 * saturate(d.z * 2.));
    if (hit.type == intersection_type::none) return horizon;
    Face face = faces[hit.primitive_id];
    float3 a = face.a.xyz, b = face.b.xyz, c = face.c.xyz;
    float2 uv = hit.triangle_barycentric_coord;
    float3 bary = float3(1. - uv.x - uv.y, uv.x, uv.y);
    float3 weighted = cross(b - a, c - a);
    float area = max(1.e-6, length(weighted));
    float3 normal = weighted / area;
    float3 edges = max(float3(.0001), float3(length(b - c), length(c - a), length(a - b)));
    float3 distances = bary * area / edges;
    float thickness = max(t * cone, 1.e-5);
    float ndv = abs(dot(d, normal));
    float gap = min(distances.x, min(distances.y, distances.z)) * sqrt(max(.10, ndv)) / thickness;
    float ink = 1. - smoothstep(.39, 1.41, gap);
    float weight = smoothstep(1.3, 5.8, area / ((edges.x + edges.y + edges.z) * thickness));
    float3 base = float3(.007, .021, .046) * (.32 + .9 * ndv + .54 * abs(normal.z));
    bool gherkin = int(face.a.w) == 16;
    float3 line = gherkin ? float3(3.15, 1.61, .397) : float3(.20, .65, 1.06);
    float fade = exp(-t * .0028);
    return mix(horizon, base + line * ink * (.04 + .96 * weight) * (gherkin ? 1. : .57), fade);
}

kernel void traceCity(constant Frame &f [[buffer(0)]], device const uint *pack [[buffer(1)]],
                      device const float4 *crowns [[buffer(6)]], texture2d<float> planes [[texture(9)]],
                      texture3d<float> streetLight [[texture(10)]],
                      device const uint *levels [[buffer(5)]],
                      World world [[buffer(2)]], device const Shop *windows [[buffer(3)]],
                      device const CourseField &courses [[buffer(4)]], texture2d_array<float> displays [[texture(6)]],
                      texture2d<float> glow [[texture(8)]], texture2d<float> aggregate [[texture(7)]], texture2d<float, access::sample> env [[texture(2)]],
                      texture2d<float> relief [[texture(3)]], texture2d<float> lamps [[texture(4)]],
                      texture2d<float> leaves [[texture(5)]], texture2d<float, access::sample> old [[texture(0)]],
                      texture2d<float, access::write> dst [[texture(1)]], uint2 at [[thread_position_in_grid]]) {
    float2 size = f.options.xy, uv = (float2(at) + .5) / size;
    float2 q = (uv + (fract(f.jitter.xy) - .5) / size - .5) * float2(2, -2);
    Camera eye = f.now;
    float3 D = normalize(eye.forward.xyz + q.x * eye.right.xyz * eye.right.w + q.y * eye.up.xyz * eye.up.w);
    device const uint *indices = pack + 4 + 3 * pack[1];
    FaceTable faces = {reinterpret_cast<device const packed_float3 *>(pack + 4),
                       indices, indices + 3 * pack[2],
                       reinterpret_cast<device const uchar *>(levels + 2), levels[0], levels[1]};
    Day sun = lighting(f.options.z, env, relief, lamps, leaves, glow, planes, crowns);
    float t;
    bool mesh = !movingView && f.jitter.z > .5;
    float cone = 2. * eye.up.w / size.y;
    float3 c;
    if (mesh) c = inspectMesh(eye.eye.xyz, D, world, faces, sun, cone, t);
    else {
        c = city(eye.eye.xyz, D, world, faces, sun, cone, t, windows, courses, displays, aggregate, streetLight, float4(float2(at),f.jitter.xy));
    }
    if (!mesh && sun.dusk > .5)
        c += redLights(eye.eye.xyz, D, t);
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
            // The normal history would leave a third of the first
            // shadow sample visible after sixteen exposures. Only here
            // accumulate a true running mean as the camera settles.
            if (w>.93 && f.jitter.z<0. && sun.dusk<.5) {
                float3 point=eye.eye.xyz+D*t;
                if (point.z<23. && all(abs(point.xy-float2(128.,320.))<320.))
                    w=min(w,-f.jitter.z);
            }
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
            result += min(c, 3.) * smoothstep(.132, .55, power);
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
        c += lights.sample(linearFilter, uv).rgb * .173 + max(neighbours - .12, 0.) * .077;
        c *= float3(1.084, 1.106, 1.14);
    } else
        c += clamp((c - neighbours) * .33, -.029, .048);
    float3 glare = max(neighbours - .81, 0.);
    c += min(glare, float3(2.)) * .018;
    c = curve(max(c, 0.) * (1.075 - .29 * dot(uv - .5, uv - .5)));
    c = pow(c, 1. / 2.2);
    c += (hash(float2(at)) - .5) * .005;
    dst.write(float4(c, 1), at);
}
