uniform sampler2D DiffuseSampler0;
uniform sampler2D DiffuseDepthSampler;
uniform vec2 OutSize;

in vec2 screenUv;
out vec4 fragColor;

void main() {
    float baseDepth = texture(DiffuseDepthSampler, screenUv).r;
    if (baseDepth < 1.0) {
        fragColor = texture(DiffuseSampler0, screenUv);
        gl_FragDepth = baseDepth;
        return;
    }
    const vec2 OFFSETS[4] = vec2[4](vec2(1, 0), vec2(-1, 0), vec2(0, 1), vec2(0, -1));
    float nearest = 1.0;
    float opacity = 0.0;
    for (int i = 0; i < 4; ++i) {
        vec2 uv = clamp(screenUv + OFFSETS[i] / OutSize, vec2(0.0), vec2(1.0));
        float depth = texture(DiffuseDepthSampler, uv).r;
        if (depth < 1.0) {
            nearest = min(nearest, depth);
            opacity = max(opacity, texture(DiffuseSampler0, uv).a * 0.8);
        }
    }
    gl_FragDepth = min(1.0, nearest + 0.0004);
    fragColor = vec4(1.0, 1.0, 1.0, opacity);
}
