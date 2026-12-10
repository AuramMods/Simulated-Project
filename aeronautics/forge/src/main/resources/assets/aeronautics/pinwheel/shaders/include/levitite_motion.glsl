uniform vec3 offset;
uniform vec3 linearVelocity;
uniform vec3 angularVelocity;
uniform vec3 sublevelPosition;
uniform mat3 currentOrientation;
uniform float materialTransitionSpeed;
uniform mat3 materialMatrixSlow;
uniform mat3 materialMatrixFast;

vec3 crystalVelocity(vec3 position) {
    return linearVelocity + cross(angularVelocity, position - offset);
}

float crystalMotion(vec3 velocity) {
    return smoothstep(0.0, max(0.01, materialTransitionSpeed * 2.0), length(velocity));
}

vec3 crystalDrag(vec3 velocity, float speed) {
    return mix(materialMatrixSlow * velocity, materialMatrixFast * velocity, speed);
}
