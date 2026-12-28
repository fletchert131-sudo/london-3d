inline float humidity(float3 p) {
    float3 i = floor(p);
    float3 f = fract(p);
    f = f * f * (3. - 2. * f);
    float2 cell = i.xy + float2(29., 103.) * i.z;
    float2 next = cell + float2(29., 103.);
    float2 x = float2(1., 0.), y = float2(0., 1.);
    float a = mix(mix(hash(cell), hash(cell + x), f.x), mix(hash(cell + y), hash(cell + x + y), f.x), f.y);
    float b = mix(mix(hash(next), hash(next + x), f.x), mix(hash(next + y), hash(next + x + y), f.x), f.y);
    return mix(a, b, f.z);
}
inline float cloudMass(float3 p, bool fine) {
    float h = p.z;
    if (h < 0. || h > 1.)
        return 0.;
    float3 uv = float3(p.xy * float2(1.03, 1.327) + float2(7.1, .38) + h * .138, h * .65);
    float n = humidity(uv) * .492 + humidity(uv * 2.24 + 16.) * .246 + humidity(uv * 4.16 + 54.) * .136;
    if (fine)
        n += humidity(uv * 9.84) * .071 + humidity(uv * 22.14) * .038 + humidity(uv * 49.3) * .023 +
             humidity(uv * 98.1) * .012;
    else
        n += .06;
    float cap = .602 + .254 * pow(abs(2. * h - 1.), 2.7);
    return saturate((n - cap) * 8.65);
}
kernel void clouds(texture2d<float, access::write> dst [[texture(0)]], uint2 at [[thread_position_in_grid]]) {
    float2 uv = (float2(at) + .5) / float2(dst.get_width(), dst.get_height());
    float az = uv.x * PI * 2., el = uv.y * PI * .5;
    float3 dir = float3(cos(az) * cos(el), sin(az) * cos(el), sin(el));
    float dz = .054 + dir.z * .936;
    float trans = 1., sun = 0., ambient = 0.;
    float first = 1.43 / dz;
    float ds = .31 / (48. * dz);
    float3 toward = normalize(float3(-.98, -.31, .32));
    float offset = hash(float2(at));
    for (int j = 0; j < 48; j++) {
        float u = (float(j) + offset);
        float3 p = float3(dir.xy * (first + ds * u), u / 48.);
        float m = cloudMass(p, true);
        if (m > .001) {
            float tau = 0.;
            for (int k = 1; k < 6; k++) {
                float s = float(k);
                tau += cloudMass(p + toward * float3(1., 1., 2.24) * (.026 * s * s), false) * (.42 * s);
            }
            float a = 1. - exp(-ds * m * 26.);
            float energy = trans * a;
            float powder = .72 + .28 * (1. - exp(-m * 4.));
            sun += energy * exp(-tau * 1.65) * powder;
            ambient += energy * (.47 + .53 * p.z) * (.66 + .34 * powder);
            trans *= 1. - a;
            if (trans < .005)
                break;
        }
    }
    float2 wisps = dir.xy * float2(3.1, 10.5) / max(dir.z, .037);
    float ice = smoothstep(.415, .73, layers(wisps + float2(.1, .49) * noise(wisps * .8)));
    dst.write(float4(trans, sun, ambient, ice), at);
}
inline float3 atmosphere(float3 d, thread const Day &l, bool detail) {
    constexpr sampler polar(coord::normalized, s_address::repeat, t_address::clamp_to_edge, filter::linear,
                            mip_filter::linear);
    float y = saturate(d.z), mu = dot(d, l.sun);
    float2 st = float2(atan2(d.y, d.x) / (2. * PI), asin(y) * (.5 / PI) * 4.);
    float4 cloud = l.env.sample(polar, st, level(detail ? .15 : 1.));
    float low = exp(-y * 6.7);
    float halo = pow(saturate(mu), 5.);
    float sun = pow(saturate(mu), 26.);
    float dawn = saturate(.75 - l.sun.z) * 1.83;
    float3 zenith = mix(float3(.031, .149, .39), float3(.058, .164, .37), dawn);
    float3 mist = mix(float3(.534, .623, .741), float3(.462, .451, .461), dawn);
    float3 sky = mix(zenith, mist, exp(-pow(y * 9.7, .83)));
    sky += float3(1.05, .544, .25) * halo * (.11 + low * 1.48) * dawn;
    sky += float3(.41, .49, .58) * cloud.w * (.09 + .14 * y) * smoothstep(.026, .25, y);
    float3 sunColor = mix(float3(1., .984, .93), float3(1.36, .902, .576), dawn);
    float3 fill = mix(float3(.48, .627, .802), float3(.152, .183, .257), dawn);
    float3 shade = cloud.z * fill + cloud.y * sunColor * (.994 + .616 * halo + .98 * sun);
    float3 lit = mix(sky, sky * cloud.x + shade, smoothstep(.017, .094, y) * .88);
    lit += sunColor * (.22 * halo + .56 * sun + 2.4 * exp(-142. * (1. - mu)) + 35. * exp(-12400. * (1. - mu))) *
           (.2 + .8 * cloud.x);
    if (l.dusk < .5)
        return lit;
    float west = pow(saturate(dot(normalize(d.xy + float2(.001)), float2(-.985, -.173))), 3.);
    float3 twilight = mix(float3(.013, .035, .105), float3(.146, .186, .286), exp(-y * 9.4));
    twilight += float3(.359, .124, .047) * exp(-y * 13.2) * (.13 + west);
    float3 twilightCloud = cloud.z * float3(.067, .092, .163) + cloud.y * float3(.152, .129, .159) * (.29 + west);
    twilight = mix(twilight, twilight * cloud.x + twilightCloud, smoothstep(.014, .12, y) * .84);
    float city = pow(max(.0, d.y * .5 + .5), 3.);
    float3 midnight = float3(.003, .008, .022) + float3(.013, .043, .097) * exp(-y * 4.);
    float3 scatter = mix(float3(.028, .019, .009), float3(.084, .042, .023), .21 + .62 * west + .16 * city);
    midnight += scatter * exp(-y * 14.);
    float3 moon = cloud.z * float3(.018, .025, .043) + cloud.y * float3(.013, .021, .039);
    midnight = mix(midnight, midnight * cloud.x + moon, smoothstep(.018, .165, y) * .59);
    midnight += float3(.004, .006, .014) * cloud.w * smoothstep(.03, .28, y);
    return mix(twilight, midnight, l.night);
}
