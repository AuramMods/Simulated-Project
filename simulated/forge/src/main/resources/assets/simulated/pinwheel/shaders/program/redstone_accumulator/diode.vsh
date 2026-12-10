#include veil:light
#include veil:fog

layout(location = 0) in vec3 Position;
layout(location = 1) in vec4 Color;
layout(location = 2) in vec2 UV0;
layout(location = 3) in ivec2 UV2;

uniform sampler2D Sampler2;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform int FogShape;
out vec4 intensityAndColor;
out vec2 atlasUv;
out vec4 sceneLight;
out float fogDistance;

void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);
    intensityAndColor = Color;
    atlasUv = UV0;
    sceneLight = minecraft_sample_lightmap(Sampler2, UV2);
    fogDistance = fog_distance(ModelViewMat, Position, FogShape);
}
