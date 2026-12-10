package dev.simulated_team.simulated.neoforge.mixin.compatibility;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.simulated_team.simulated.neoforge.client.GlueOutlineRenderBuffers;
import net.createmod.catnip.outliner.AABBOutline;
import net.createmod.catnip.render.BindableTexture;
import net.createmod.catnip.render.SuperRenderTypeBuffer;
import net.createmod.ponder.enums.PonderSpecialTextures;
import net.minecraft.client.renderer.RenderType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(value = AABBOutline.class, remap = false)
abstract class GlueOutlineMixin {
    @WrapOperation(method = "renderBoxFace", at = @At(value = "INVOKE",
            target = "Lnet/createmod/catnip/render/SuperRenderTypeBuffer;getLateBuffer(Lnet/minecraft/client/renderer/RenderType;)Lcom/mojang/blaze3d/vertex/VertexConsumer;"))
    private VertexConsumer simulated$deferGlueFaces(final SuperRenderTypeBuffer buffer, final RenderType type,
                                                    final Operation<VertexConsumer> original,
                                                    @Local final BindableTexture texture,
                                                    @Local(argsOnly = true) final boolean cull) {
        if (GlueOutlineRenderBuffers.isCollecting()) {
            return GlueOutlineRenderBuffers.getBuffer(texture, cull);
        }
        return original.call(buffer, type);
    }

    @WrapOperation(method = "renderBox", at = {
            @At(value = "INVOKE", target = "Lnet/createmod/catnip/render/SuperRenderTypeBuffer;m_6299_(Lnet/minecraft/client/renderer/RenderType;)Lcom/mojang/blaze3d/vertex/VertexConsumer;"),
            @At(value = "INVOKE", target = "Lnet/createmod/catnip/render/SuperRenderTypeBuffer;getBuffer(Lnet/minecraft/client/renderer/RenderType;)Lcom/mojang/blaze3d/vertex/VertexConsumer;")
    })
    private VertexConsumer simulated$deferGlueEdges(final SuperRenderTypeBuffer buffer, final RenderType type,
                                                    final Operation<VertexConsumer> original) {
        if (GlueOutlineRenderBuffers.isCollecting()) {
            return GlueOutlineRenderBuffers.getBuffer(PonderSpecialTextures.BLANK, true);
        }
        return original.call(buffer, type);
    }
}
