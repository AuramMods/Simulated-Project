#include veil:camera

layout(location = 0) in vec3 Position;
layout(location = 1) in vec4 Color;
layout(location = 2) in vec2 UV0;
layout(location = 3) in ivec2 UV2;

uniform mat4 ProjMat;
uniform mat4 ModelViewMat;
out vec2 seaUv;
out vec2 shadowUv;
out vec4 layerTint;
out float seaHeight;

void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);
    seaUv = UV0;
    shadowUv = vec2(UV2);
    layerTint = Color;
    seaHeight = Position.y + VeilCamera.CameraPosition.y;
}
