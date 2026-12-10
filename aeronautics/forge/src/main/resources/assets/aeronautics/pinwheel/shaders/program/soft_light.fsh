uniform sampler2D DiffuseSampler0;
uniform sampler2D DiffuseDepthSampler;
uniform sampler2D MainSampler;
uniform sampler2D MainDepthSampler;

in vec2 texCoord;
out vec4 fragColor;

void main() {
    vec4 scene = texture(MainSampler, texCoord);
    vec4 heat = texture(DiffuseSampler0, texCoord);
    float sceneDepth = texture(MainDepthSampler, texCoord).r;
    float heatDepth = texture(DiffuseDepthSampler, texCoord).r;
    float visible = step(heatDepth, sceneDepth) * heat.a;
    vec3 illumination = scene.rgb + 0.6 * (1.0 - scene.rgb) * heat.rgb;
    fragColor = vec4(mix(scene.rgb, illumination, visible), scene.a);
}
