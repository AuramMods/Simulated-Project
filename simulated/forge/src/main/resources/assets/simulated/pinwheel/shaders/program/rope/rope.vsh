#include veil:light
#include veil:fog
#include simulated:block_light

layout(location = 0) in vec3 Position;
layout(location = 1) in vec4 Color;
layout(location = 2) in vec2 UV0;
layout(location = 3) in ivec2 UV2;
layout(location = 4) in vec3 Normal;

uniform sampler2D Sampler2;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform mat3 NormalMat;
uniform int FogShape;
out vec2 ropeUv;
out vec4 tint;
out vec3 lightmapColor;
out vec2 lightmapUv;
out vec3 ropeNormal;
out float fogDistance;

void main() {
    gl_Position = ProjMat * ModelViewMat * vec4(Position, 1.0);
    ropeUv = UV0;
    tint = vec4(Color.rgb * block_brightness(Normal), Color.a);
    lightmapColor = minecraft_sample_lightmap(Sampler2, UV2).rgb;
    lightmapUv = minecraft_sample_lightmap_coords(UV2);
    ropeNormal = NormalMat * Normal;
    fogDistance = fog_distance(ModelViewMat, Position, FogShape);
}
