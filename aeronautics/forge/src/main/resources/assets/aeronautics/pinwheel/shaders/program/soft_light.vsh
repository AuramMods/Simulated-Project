layout(location = 0) in vec3 Position;
out vec2 texCoord;

void main() {
    texCoord = 0.5 * (Position.xy + 1.0);
    gl_Position = vec4(Position, 1.0);
}
