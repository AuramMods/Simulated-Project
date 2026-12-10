#include veil:fog
#include veil:light
#include simulated:block_light

layout(location = 0) in vec3 Position;
layout(location = 1) in vec4 Color;
layout(location = 2) in vec2 UV0;
layout(location = 3) in ivec2 UV2;
layout(location = 4) in vec3 Normal;

uniform sampler2D Sampler2;
uniform mat4 ModelViewMat;
uniform vec3 ChunkOffset;
uniform int FogShape;
uniform float SableEnableNormalLighting;
uniform float SableSkyLightScale;
uniform mat3 NormalMat;

out VertexData {
    vec4 lightColor;
    vec2 uv;
    float fogDistance;
} crystal;

void main() {
    vec3 position = Position + ChunkOffset;
    vec4 lightmap = minecraft_sample_lightmap(Sampler2, ivec2(float(UV2.x), float(UV2.y) * SableSkyLightScale));
    vec3 normal = inverse(NormalMat) * mat3(ModelViewMat) * Normal;
    crystal.lightColor = Color * lightmap;
    crystal.lightColor.rgb *= mix(1.0, block_brightness(normal), SableEnableNormalLighting);
    crystal.fogDistance = fog_distance(position, FogShape);
    crystal.uv = UV0;
    gl_Position = vec4(position, 1.0);
}
