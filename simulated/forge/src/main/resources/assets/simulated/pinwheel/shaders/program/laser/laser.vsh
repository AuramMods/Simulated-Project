layout(location = 0) in vec3 Position;
layout(location = 1) in vec2 UV;
layout(location = 2) in vec4 Color;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
out vec2 beamRange;
out vec4 tint;
out float distanceToCamera;

void main() {
    vec4 cameraPosition = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * cameraPosition;
    beamRange = UV;
    tint = Color;
    distanceToCamera = length(cameraPosition.xyz);
}
