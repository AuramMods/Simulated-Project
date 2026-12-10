package dev.simulated_team.simulated.neoforge.client;

import com.google.common.collect.ImmutableMap;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexSorting;
import com.simibubi.create.AllSpecialTextures;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.index.SimRenderTypes;
import dev.simulated_team.simulated.index.SimSpecialTextures;
import net.createmod.catnip.render.BindableTexture;
import net.createmod.ponder.enums.PonderSpecialTextures;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.joml.Matrix4f;

@Mod.EventBusSubscriber(modid = Simulated.MOD_ID, value = Dist.CLIENT)
public final class GlueOutlineRenderBuffers {
    private static final MultiBufferSource.BufferSource OUTLINES = MultiBufferSource.immediateWithBuffers(ImmutableMap.of(
            SimRenderTypes.glueOutline(AllSpecialTextures.GLUE.getLocation(), true), new BufferBuilder(256),
            SimRenderTypes.glueOutline(AllSpecialTextures.GLUE.getLocation(), false), new BufferBuilder(256),
            SimRenderTypes.glueOutline(SimSpecialTextures.HONEY_GLUE.getLocation(), true), new BufferBuilder(256),
            SimRenderTypes.glueOutline(SimSpecialTextures.HONEY_GLUE.getLocation(), false), new BufferBuilder(256),
            SimRenderTypes.glueOutline(PonderSpecialTextures.BLANK.getLocation(), true), new BufferBuilder(256)
    ), new BufferBuilder(256));
    private static final Matrix4f WORLD_PROJECTION = new Matrix4f();
    private static final Matrix4f WORLD_MODEL_VIEW = new Matrix4f();
    private static boolean collecting;
    private static boolean pending;
    private static VertexSorting worldSorting;

    private GlueOutlineRenderBuffers() {}

    public static VertexConsumer getBuffer(final BindableTexture texture, final boolean cull) {
        pending = true;
        return OUTLINES.getBuffer(SimRenderTypes.glueOutline(texture.getLocation(), cull));
    }

    public static boolean isCollecting() {
        return collecting;
    }

    public static void collect(final Runnable renderOutline) {
        final boolean previous = collecting;
        collecting = true;
        try {
            renderOutline.run();
        } finally {
            collecting = previous;
        }
    }

    @SubscribeEvent
    public static void captureWorldMatrices(final RenderLevelStageEvent event) {
        if (event.getStage() == RenderLevelStageEvent.Stage.AFTER_LEVEL && pending) {
            WORLD_PROJECTION.set(RenderSystem.getProjectionMatrix());
            WORLD_MODEL_VIEW.set(RenderSystem.getModelViewMatrix());
            worldSorting = RenderSystem.getVertexSorting();
        }
    }

    public static void draw() {
        if (!pending || worldSorting == null) {
            return;
        }

        // Veil's post-processing follows AFTER_LEVEL. Draw on the final scene before the GUI clears world depth.
        final Matrix4f projection = RenderSystem.getProjectionMatrix();
        final VertexSorting sorting = RenderSystem.getVertexSorting();
        final PoseStack modelView = RenderSystem.getModelViewStack();
        modelView.pushPose();
        modelView.last().pose().set(WORLD_MODEL_VIEW);
        RenderSystem.applyModelViewMatrix();
        RenderSystem.setProjectionMatrix(WORLD_PROJECTION, worldSorting);
        try {
            OUTLINES.endBatch();
        } finally {
            pending = false;
            worldSorting = null;
            modelView.popPose();
            RenderSystem.applyModelViewMatrix();
            RenderSystem.setProjectionMatrix(projection, sorting);
        }
    }
}
