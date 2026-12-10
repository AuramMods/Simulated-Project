#include veil:fog

uniform sampler2D TextureSheet;
uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
in vec4 lensTint;
in vec2 atlasUv;
in vec4 sceneLight;
in float fogDistance;
out vec4 fragColor;

void main() {
    vec4 mask = texture(TextureSheet, atlasUv);
    if (mask.a < 0.05) {
        discard;
    }
    vec3 coloredGlass = 0.18 * mask.rgb + lensTint.rgb * (0.28 + 0.72 * mask.r);
    coloredGlass += 0.21 * smoothstep(0.67, 1.0, mask.r);
    vec4 base = vec4(coloredGlass, mask.a * lensTint.a) * sceneLight * ColorModulator;
    fragColor = linear_fog(base, fogDistance, FogStart, FogEnd, FogColor);
}
