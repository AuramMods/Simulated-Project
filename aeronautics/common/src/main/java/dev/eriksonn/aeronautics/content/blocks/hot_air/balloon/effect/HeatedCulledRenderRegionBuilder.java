package dev.eriksonn.aeronautics.content.blocks.hot_air.balloon.effect;

import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.eriksonn.aeronautics.index.AeroTags;
import dev.ryanhcode.sable.render.region.SimpleCulledRenderRegionBuilder;
import dev.ryanhcode.sable.util.LevelAccelerator;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import org.jetbrains.annotations.NotNull;
import org.joml.Matrix4f;

public class HeatedCulledRenderRegionBuilder extends SimpleCulledRenderRegionBuilder {
    private final BlockPos worldOrigin;
    private final LevelAccelerator accelerator;

    public HeatedCulledRenderRegionBuilder(final BlockPos worldOrigin, final LevelAccelerator accelerator, final int gridSize) {
        super(gridSize);
        this.worldOrigin = worldOrigin;
        this.accelerator = accelerator;
    }

    /**
     * Renders all cubes into the specified consumer.
     *
     * @param consumer The consumer to draw cubes into
     */
    public void render(@NotNull final Matrix4f matrix4f, @NotNull final VertexConsumer consumer) {
        final BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        for (final Cube cube : this.getCubes()) {
            final int x0 = cube.x();
            final int y0 = cube.y();
            final int z0 = cube.z();
            final int x1 = cube.x() + cube.sizeX();
            final int y1 = cube.y() + cube.sizeY();
            final int z1 = cube.z() + cube.sizeZ();

            if (this.shouldFaceRender(cube, Direction.NORTH)) {
                final Direction dir = Direction.NORTH;
                vertex(matrix4f, consumer, x0, y0, z0, 0, 0, dir);
                vertex(matrix4f, consumer, x0, y1, z0, 0, 1, dir);
                vertex(matrix4f, consumer, x1, y1, z0, 1, 1, dir);
                vertex(matrix4f, consumer, x1, y0, z0, 1, 0, dir);
            }

            if (this.shouldFaceRender(cube, Direction.EAST)) {
                final Direction dir = Direction.EAST;
                vertex(matrix4f, consumer, x1, y0, z0, 0, 0, dir);
                vertex(matrix4f, consumer, x1, y1, z0, 0, 1, dir);
                vertex(matrix4f, consumer, x1, y1, z1, 1, 1, dir);
                vertex(matrix4f, consumer, x1, y0, z1, 1, 0, dir);
            }

            if (this.shouldFaceRender(cube, Direction.SOUTH)) {
                final Direction dir = Direction.SOUTH;
                vertex(matrix4f, consumer, x1, y0, z1, 1, 0, dir);
                vertex(matrix4f, consumer, x1, y1, z1, 1, 1, dir);
                vertex(matrix4f, consumer, x0, y1, z1, 0, 1, dir);
                vertex(matrix4f, consumer, x0, y0, z1, 0, 0, dir);
            }

            if (this.shouldFaceRender(cube, Direction.WEST)) {
                final Direction dir = Direction.WEST;
                vertex(matrix4f, consumer, x0, y0, z1, 1, 0, dir);
                vertex(matrix4f, consumer, x0, y1, z1, 1, 1, dir);
                vertex(matrix4f, consumer, x0, y1, z0, 0, 1, dir);
                vertex(matrix4f, consumer, x0, y0, z0, 0, 0, dir);
            }

            if (this.shouldFaceRender(cube, Direction.DOWN)) {
                final Direction dir = Direction.DOWN;
                if (this.accelerator.getBlockState(pos.set(cube.x(), cube.y() - 1, cube.z()).offset(this.worldOrigin)).is(AeroTags.BlockTags.AIRTIGHT)) {
                    vertex(matrix4f, consumer, x0, y0, z0, 0, 1, dir);
                    vertex(matrix4f, consumer, x1, y0, z0, 1, 1, dir);
                    vertex(matrix4f, consumer, x1, y0, z1, 1, 0, dir);
                    vertex(matrix4f, consumer, x0, y0, z1, 0, 0, dir);
                }
            }

            if (this.shouldFaceRender(cube, Direction.UP)) {
                final Direction dir = Direction.UP;
                vertex(matrix4f, consumer, x0, y1, z1, 0, 1, dir);
                vertex(matrix4f, consumer, x1, y1, z1, 1, 1, dir);
                vertex(matrix4f, consumer, x1, y1, z0, 1, 0, dir);
                vertex(matrix4f, consumer, x0, y1, z0, 0, 0, dir);
            }
        }
    }

    private static void vertex(final Matrix4f matrix, final VertexConsumer consumer,
                               final int x, final int y, final int z, final float u, final float v,
                               final Direction normal) {
        consumer.vertex(matrix, x, y, z)
                .uv(u, v)
                .color(255, 255, 255, 255)
                .normal(normal.getStepX(), normal.getStepY(), normal.getStepZ())
                .endVertex();
    }
}
