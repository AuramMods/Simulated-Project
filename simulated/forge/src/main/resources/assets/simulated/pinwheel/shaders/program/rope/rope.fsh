#include veil:fog

uniform sampler2D Sampler0;
uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
in vec2 ropeUv;
in vec4 tint;
// #veil:light_color
in vec3 lightmapColor;
// #veil:light_uv
in vec2 lightmapUv;
// #veil:normal
in vec3 ropeNormal;
in float fogDistance;
out vec4 fragColor;

void main() {
    // #veil:albedo
    vec4 thread = texture(Sampler0, ropeUv) * tint * ColorModulator;
    if (thread.a < 0.06) {
        discard;
    }
    thread.rgb *= lightmapColor;
    fragColor = linear_fog(thread, fogDistance, FogStart, FogEnd, FogColor);
}
