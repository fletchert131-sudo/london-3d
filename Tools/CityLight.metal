#include <metal_stdlib>
#include <metal_raytracing>
using namespace metal;
using namespace raytracing;

// 2 m lattice over a 640 m square. A Fibonacci hemisphere gives adjacent
// probes the same directions. Store diffuse response to the two actual suns,
// plus sky and foliage separately so overcast light and shade stay cool.
kernel void survey(device const uint *pack [[buffer(0)]],
                   primitive_acceleration_structure world [[buffer(1)]],
                   device uchar4 *samples [[buffer(2)]], constant uint &layer [[buffer(3)]],
                   uint2 ij [[thread_position_in_grid]]) {
    device const packed_float3 *xyz = reinterpret_cast<device const packed_float3 *>(pack+4);
    device const uint *tri = pack+4+3*pack[1];
    device const uint *attributes = tri+3*pack[2];
    float3 p=float3(2.*float2(ij)+float2(-191.,1.), .48+2.*float(layer));
    float3 late=normalize(float3(-.98,-.31,.236)), day=normalize(float3(-.46,-.61,.75));
    intersector<triangle_data> query;
    query.assume_geometry_type(geometry_type::triangle);
    float4 field=0.;
    constexpr uint rays=96;
    for (uint i=0;i<rays;++i) {
        float z=(float(i)+.5)/float(rays), a=2.39996323*float(i);
        float3 view=float3(float2(cos(a),sin(a))*sqrt(1.-z*z),z);
        auto hit=query.intersect(ray(p,view,.02,610.),world);
        if (hit.type==intersection_type::none) {
            field.z+=1.;
            continue;
        }
        uint j=hit.primitive_id;
        uint m=attributes[j]&255u;
        if (m==41u || m==5u) {
            // An opaque triangle bounds a translucent spray of leaves.
            field.w+=1.-smoothstep(1.,20.,hit.distance);
            field.z+=.21;
            continue;
        }
        if (hit.distance>160.) continue;
        float3 u=xyz[tri[j*3]], v=xyz[tri[j*3+1]], w=xyz[tri[j*3+2]];
        float3 normal=normalize(cross(v-u,w-u));
        if (dot(normal,view)>0.) normal=-normal;
        float3 q=p+hit.distance*view+normal*.024;
        float weight=(1.-smoothstep(42.,160.,hit.distance))*(.6+.6*abs(dot(view,normal)));
        for (uint k=0;k<2;++k) {
            float3 sun=k==0?late:day;
            float facing=dot(normal,sun);
            if (facing<=0.) continue;
            auto cover=query.intersect(ray(q,sun,.01,1500.),world);
            if (cover.type==intersection_type::none) field[k]+=weight*facing;
        }
    }
    samples[ij.y*320+ij.x]=uchar4(round(255.*saturate(field*float4(4.,4.,1.,1.)/float(rays))));
}
