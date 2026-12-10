layout(location = 0) in vec3 Position;
layout(location = 1) in vec2 UV0;
layout(location = 2) in vec4 Color;
layout(location = 3) in vec3 Normal;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform float CutoffY;

out vec2 faceUv;
out vec4 tint;
out float filled;
flat out int horizontal;

void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);
    faceUv = UV0;
    tint = Color;
    filled = Position.y - CutoffY;
    horizontal = int(abs(Normal.y) > 0.5);
}
