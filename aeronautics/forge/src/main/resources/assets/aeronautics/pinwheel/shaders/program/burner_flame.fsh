#include veil:fog

uniform sampler2D FirePalette;
uniform float FlameRenderTime;
uniform float Intensity;
uniform float Palette;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;

in vec2 flameUv;
in float fogDistance;
out vec4 fragColor;

void main() {
    vec2 cell = (floor(flameUv * 40.0) + 0.5) / 40.0;
    float strength = clamp(Intensity, 0.0, 1.0);
    float lift = FlameRenderTime * (3.5 + strength);
    float height = cell.y / mix(0.44, 0.92, strength);
    float curl = sin(lift - 8.0 * height) + 0.45 * sin(1.7 * lift - 14.0 * height);
    float center = 0.5 + curl * height * 0.064;
    float radius = mix(0.22, 0.41, strength) * pow(max(0.0, 1.0 - height), 0.85);
    radius *= 0.81 + 0.19 * cos(2.0 * lift - 11.0 * height);

    if (height > 1.0 || abs(cell.x - center) >= radius) {
        discard;
    }

    float core = 1.0 - abs(cell.x - center) / radius;
    float heat = clamp(0.21 + 0.68 * core - 0.43 * height + 0.22 * strength, 0.0, 1.0);
    vec3 ember = texture(FirePalette, vec2((6.0 * heat + 0.5) / 7.0, Palette)).rgb;
    fragColor = linear_fog(vec4(ember, 1.0), fogDistance, FogStart, FogEnd, FogColor);
}
