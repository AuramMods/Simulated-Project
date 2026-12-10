uniform sampler2D Sampler0;
uniform sampler2D Sampler1;
uniform vec4 ColorModulator;
uniform float Scroll;

in vec2 faceUv;
in vec4 tint;
in float filled;
flat in int horizontal;
out vec4 fragColor;

void main() {
    float heat = smoothstep(0.0, 0.8, filled);
    if (heat < 0.01) {
        discard;
    }
    vec4 pattern;
    if (horizontal == 1) {
        float frame = mod(floor(-Scroll * 16.0), 16.0);
        vec2 cell = (floor(fract(faceUv) * 16.0) + 0.5) / 16.0;
        pattern = texture(Sampler1, vec2(cell.x, (frame + cell.y) / 16.0));
    } else {
        float drift = sin(faceUv.x * 6.283185 + Scroll * 1.3) * 0.08;
        pattern = texture(Sampler0, fract(faceUv + vec2(0.0, Scroll + drift)));
    }
    fragColor = tint * pattern * ColorModulator;
    fragColor.a *= heat;
}
