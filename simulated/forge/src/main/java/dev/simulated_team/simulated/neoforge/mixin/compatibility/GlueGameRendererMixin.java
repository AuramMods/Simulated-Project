package dev.simulated_team.simulated.neoforge.mixin.compatibility;

import dev.simulated_team.simulated.neoforge.client.GlueOutlineRenderBuffers;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(GameRenderer.class)
abstract class GlueGameRendererMixin {
    @Inject(method = "render", at = @At(value = "INVOKE", shift = At.Shift.AFTER,
            target = "Lcom/mojang/blaze3d/pipeline/RenderTarget;bindWrite(Z)V"))
    private void simulated$drawGlueBeforeHud(final CallbackInfo callback) {
        GlueOutlineRenderBuffers.draw();
    }
}
