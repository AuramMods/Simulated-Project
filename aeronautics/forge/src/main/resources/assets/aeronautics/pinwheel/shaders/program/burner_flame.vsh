#include veil:fog

layout(location = 0) in vec3 Position;
layout(location = 1) in vec2 UV0;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform int FogShape;

out vec2 flameUv;
out float fogDistance;

void main() {
    vec4 viewPosition = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * viewPosition;
    flameUv = vec2(UV0.x, 1.0 - UV0.y);
    fogDistance = fog_distance(viewPosition.xyz, FogShape);
}
