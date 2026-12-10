package dev.simulated_team.simulated.content.end_sea;

import java.util.Set;
import java.util.regex.Pattern;

public final class EndSeaFadeTransformer {
    private static final Set<String> CHUNK_SHADERS = Set.of(
            "rendertype_solid", "rendertype_cutout", "rendertype_cutout_mipped",
            "rendertype_translucent", "rendertype_tripwire");
    private static final Pattern MAIN = Pattern.compile("\\bvoid\\s+main\\s*\\(\\s*\\)\\s*\\{");
    private static final String UNIFORMS = """
            uniform float EndSeaCameraY;
            uniform vec3 SimulatedEndSeaUp;
            """;
    private static final String FADE = """
                if (EndSeaCameraY != 0.0) {
                    float depth = -dot((ModelViewMat * vec4(Position + ChunkOffset, 0.0)).xyz, SimulatedEndSeaUp) - EndSeaCameraY;
                    vertexColor.rgb = mix(vertexColor.rgb, vec3(0.172, 0.156, 0.218), clamp(depth / 30.0, 0.0, 1.0));
                }
            """;

    private EndSeaFadeTransformer() {}

    public static String apply(final String shaderName, final String source) {
        if (!CHUNK_SHADERS.contains(shaderName) || !source.contains("vec3 pos = Position + ChunkOffset")
                || !source.contains("vertexColor =")) {
            return source;
        }

        final var main = MAIN.matcher(source);
        if (!main.find()) {
            return source;
        }
        int depth = 1;
        int index = main.end();
        for (; index < source.length(); index++) {
            final char character = source.charAt(index);
            if (character == '{') {
                depth++;
            } else if (character == '}' && --depth == 0) {
                break;
            }
        }
        if (depth != 0) {
            return source;
        }
        return source.substring(0, main.start()) + UNIFORMS + source.substring(main.start(), index)
                + FADE + source.substring(index);
    }
}
