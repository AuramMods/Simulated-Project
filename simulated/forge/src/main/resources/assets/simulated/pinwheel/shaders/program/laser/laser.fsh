#include veil:fog

uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
in vec2 beamRange;
in vec4 tint;
in float distanceToCamera;
out vec4 fragColor;

// #veil:normal
const vec3 normal = vec3(0.0, 0.0, -1.0);

void main() {
    float falloff = 1.0 - smoothstep(1.0, max(beamRange.y, 1.00001), beamRange.x);
    float fog = linear_fog_fade(distanceToCamera, FogStart, FogEnd);
    // #veil:albedo
    vec4 source = tint * ColorModulator;
    fragColor = vec4(source.rgb, source.a * falloff * fog);
}
