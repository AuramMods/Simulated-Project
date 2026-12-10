uniform sampler2D DiffuseSampler0;
uniform sampler2D DiffuseDepthSampler;
uniform sampler2D Palette;
uniform sampler2D Dither;
uniform vec4 LineColor;
uniform vec4 LineShadowColor;
uniform vec2 InSize;
uniform float PaletteOffset;
uniform float FadeScale;

in vec2 screenUv;
out vec4 fragColor;

float depthAt(vec2 uv) {
    return texture(DiffuseDepthSampler, uv).r;
}

void main() {
    float depth = depthAt(screenUv);
    if (depth >= 0.999) {
        discard;
    }
    vec2 texel = 1.0 / InSize;
    vec2 stepX = vec2(texel.x, 0.0);
    vec2 stepY = vec2(0.0, texel.y);
    float left = depthAt(screenUv - stepX);
    float right = depthAt(screenUv + stepX);
    float below = depthAt(screenUv - stepY);
    float above = depthAt(screenUv + stepY);
    float slope = max(abs(right - left), abs(above - below));
    vec4 line = mix(LineColor, LineShadowColor, step(0.0, (right - left) + (above - below)));

    vec3 sampleColor = texture(DiffuseSampler0, screenUv).rgb;
    float light = dot(sampleColor, vec3(0.25, 0.6, 0.15));
    float threshold = texture(Dither, fract(screenUv * InSize / vec2(textureSize(Dither, 0)))).r;
    float steps = float(textureSize(Palette, 0).x);
    float ramp = clamp(floor(light * (steps - 1.0) + threshold), 0.0, steps - 1.0);
    vec3 fill = texture(Palette, vec2((ramp + 0.5) / steps, PaletteOffset)).rgb;
    vec3 ink = mix(fill, line.rgb, line.a * smoothstep(0.009, 0.048, slope));

    vec2 relative = abs(screenUv * 2.0 - 1.0) * FadeScale;
    float page = 1.0 - smoothstep(0.72, 1.0, max(relative.x, relative.y));
    fragColor = vec4(ink, page * smoothstep(0.0, 0.12, page + threshold * 0.06));
}
