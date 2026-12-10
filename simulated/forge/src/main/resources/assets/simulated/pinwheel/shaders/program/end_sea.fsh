uniform float ShadowVolumeSize;
uniform float StartY;
uniform sampler2D SkySampler;
uniform sampler2D ShadowDepthSampler;
uniform sampler2D ShadowStrengthSampler;

in vec2 seaUv;
in vec2 shadowUv;
in vec4 layerTint;
in float seaHeight;
out vec4 fragColor;

void main() {
    float depth = texture(ShadowDepthSampler, shadowUv).r;
    float caster = mix(StartY - ShadowVolumeSize + 0.5, StartY, depth);
    float distanceBelow = caster - seaHeight;
    if (depth >= 1.0 || distanceBelow < 0.0 || distanceBelow >= 10.0) {
        discard;
    }
    float atmosphere = 1.0 - smoothstep(0.0, 10.0, distanceBelow);
    float shadow = texture(ShadowStrengthSampler, shadowUv).a;
    vec3 sea = texture(SkySampler, seaUv).rgb;
    fragColor = vec4(layerTint.rgb * (0.025 + sea * 0.96),
                     layerTint.a * shadow * atmosphere * atmosphere);
}
