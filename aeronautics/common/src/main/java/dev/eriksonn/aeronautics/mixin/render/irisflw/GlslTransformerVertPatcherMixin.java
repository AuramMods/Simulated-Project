package dev.eriksonn.aeronautics.mixin.render.irisflw;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;

@Pseudo
@Mixin(targets = "top.leonx.irisflw.transformer.GlslTransformerVertPatcher", remap = false)
public class GlslTransformerVertPatcherMixin {
    @ModifyExpressionValue(method = "transform", at = @At(value = "INVOKE",
            target = "Ltop/leonx/irisflw/flywheel/RenderLayerEventStateManager;isRenderingShadow()Z"))
    private boolean aeronautics$useFlywheelLightCoordinatesInShadowPass(final boolean renderingShadow) {
        // The compatibility mod skips its lightmap rewrite in shadows. Oculus then binds iris_UV2 over
        // Flywheel's overlay attribute, which the macOS OpenGL linker rejects.
        return false;
    }
}
