#include veil:fog

uniform sampler2D Sampler0;
uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
in vec4 loadTint;
in vec4 sceneLight;
in vec2 wireUv;
in float fogDistance;
out vec4 fragColor;

void main() {
    vec4 wire = texture(Sampler0, wireUv);
    if (wire.a < 0.08) {
        discard;
    }
    vec3 loadedWire = mix(wire.rgb, loadTint.rgb, clamp(loadTint.a, 0.0, 1.0));
    vec4 lit = vec4(loadedWire, wire.a) * sceneLight * ColorModulator;
    fragColor = linear_fog(lit, fogDistance, FogStart, FogEnd, FogColor);
}
