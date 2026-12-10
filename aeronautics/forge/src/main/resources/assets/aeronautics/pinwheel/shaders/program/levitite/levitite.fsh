#include veil:fog

uniform sampler2D Sampler0;
uniform sampler2D DiffuseDepthSampler;
uniform vec2 ScreenSize;
uniform int layerIndex;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;

in CrystalSurface {
    vec4 lightColor;
    vec2 uv;
    float fogDistance;
    float shimmer;
    float ghostWeight;
} surface;
out vec4 fragColor;

void main() {
    vec4 crystal = texture(Sampler0, surface.uv) * surface.lightColor;
    if (layerIndex != 0) {
        float terrainDepth = texture(DiffuseDepthSampler, gl_FragCoord.xy / ScreenSize).r;
        float separation = terrainDepth - gl_FragCoord.z;
        float occlusion = smoothstep(-0.00008, 0.00002, separation);
        vec3 hue = layerIndex < 0 ? vec3(0.44, 0.82, 1.0) : vec3(0.9, 0.58, 0.98);
        crystal.rgb = mix(crystal.rgb, hue, 0.42);
        crystal.a *= occlusion * surface.ghostWeight * 0.33;
    } else {
        crystal.rgb += (1.0 - crystal.rgb) * max(0.0, surface.shimmer) * 0.66;
    }
    if (crystal.a < 0.008) {
        discard;
    }
    fragColor = linear_fog(crystal, surface.fogDistance, FogStart, FogEnd, FogColor);
}
