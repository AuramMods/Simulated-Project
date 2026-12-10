#include veil:fog

uniform sampler2D TextureSheet;
uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
in vec4 intensityAndColor;
in vec2 atlasUv;
in vec4 sceneLight;
in float fogDistance;
out vec4 fragColor;

void main() {
    vec4 pixel = texture(TextureSheet, atlasUv);
    vec3 electrical = pixel.rgb * intensityAndColor.rgb;
    float emissive = clamp(1.0 - intensityAndColor.a, 0.0, 1.0);
    vec3 rgb = mix(electrical * sceneLight.rgb, electrical, emissive);
    fragColor = linear_fog(vec4(rgb, pixel.a) * ColorModulator, fogDistance, FogStart, FogEnd, FogColor);
}
