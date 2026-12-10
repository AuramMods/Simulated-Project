package dev.simulated_team.simulated.neoforge.mixin.compatibility;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.blaze3d.vertex.PoseStack;
import com.simibubi.create.AllSpecialTextures;
import com.simibubi.create.content.contraptions.glue.SuperGlueEntity;
import dev.engine_room.flywheel.lib.util.ShadersModHelper;
import dev.simulated_team.simulated.index.SimSpecialTextures;
import dev.simulated_team.simulated.neoforge.client.GlueOutlineRenderBuffers;
import net.createmod.catnip.outliner.AABBOutline;
import net.createmod.catnip.outliner.Outline;
import net.createmod.catnip.outliner.Outliner;
import net.createmod.catnip.render.BindableTexture;
import net.createmod.catnip.render.SuperRenderTypeBuffer;
import net.irisshaders.iris.Iris;
import net.irisshaders.iris.pipeline.IrisRenderingPipeline;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(value = Outliner.class, remap = false)
abstract class GlueOutlinerMixin {
    @WrapOperation(method = "lambda$renderOutlines$0", at = @At(value = "INVOKE",
            target = "Lnet/createmod/catnip/outliner/Outline;render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/createmod/catnip/render/SuperRenderTypeBuffer;Lnet/minecraft/world/phys/Vec3;F)V"))
    private static void simulated$collectWorldGlue(final Outline outline, final PoseStack pose, final SuperRenderTypeBuffer buffer,
                                                   final Vec3 camera, final float partialTick, final Operation<Void> original,
                                                   @Local(argsOnly = true) final Object slot) {
        if (outline instanceof AABBOutline && ShadersModHelper.isShaderPackInUse()
                && Iris.getPipelineManager().getPipelineNullable() instanceof final IrisRenderingPipeline pipeline
                && pipeline.shouldOverrideShaders()) {
            final BindableTexture texture = ((GlueOutlineParamsAccessor) outline.getParams()).simulated$getFaceTexture();
            if (texture == AllSpecialTextures.GLUE || texture == SimSpecialTextures.HONEY_GLUE
                    || slot instanceof SuperGlueEntity || slot instanceof final String name && name.startsWith("HoneyGlue")) {
                GlueOutlineRenderBuffers.collect(() -> original.call(outline, pose, buffer, camera, partialTick));
                return;
            }
        }
        original.call(outline, pose, buffer, camera, partialTick);
    }
}
