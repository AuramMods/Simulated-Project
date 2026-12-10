float block_brightness(vec3 normal) {
    vec3 squared = normal * normal;
    float lengthSquared = squared.x + squared.y + squared.z;
    if (lengthSquared == 0.0) {
        return 1.0;
    }
    float skySide = normal.y >= 0.0 ? 1.0 : 0.5;
    return dot(squared, vec3(0.6, skySide, 0.8)) / lengthSquared;
}
