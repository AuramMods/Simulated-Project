layout(vertices = 4) out;

in VertexData {
    vec4 lightColor;
    vec2 uv;
    float fogDistance;
} vertexIn[];

out PatchData {
    vec4 lightColor;
    vec2 uv;
    float fogDistance;
} vertexOut[];

void main() {
    if (gl_InvocationID == 0) {
        for (int edge = 0; edge < 4; ++edge) {
            gl_TessLevelOuter[edge] = 4.0;
        }
        gl_TessLevelInner[0] = 4.0;
        gl_TessLevelInner[1] = 4.0;
    }
    vertexOut[gl_InvocationID].lightColor = vertexIn[gl_InvocationID].lightColor;
    vertexOut[gl_InvocationID].uv = vertexIn[gl_InvocationID].uv;
    vertexOut[gl_InvocationID].fogDistance = vertexIn[gl_InvocationID].fogDistance;
    gl_out[gl_InvocationID].gl_Position = gl_in[gl_InvocationID].gl_Position;
}
