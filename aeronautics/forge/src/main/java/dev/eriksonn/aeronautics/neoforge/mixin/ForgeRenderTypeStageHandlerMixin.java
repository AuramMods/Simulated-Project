package dev.eriksonn.aeronautics.neoforge.mixin;

import com.google.common.collect.ImmutableList;
import dev.eriksonn.aeronautics.index.client.AeroRenderTypes;
import foundry.veil.forge.ForgeRenderTypeStageHandler;
import net.minecraft.client.renderer.RenderType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

@Mixin(value = ForgeRenderTypeStageHandler.class, remap = false)
public class ForgeRenderTypeStageHandlerMixin {
    @Shadow private static List<RenderType> BLOCK_LAYERS;

    @Inject(method = "setBlockLayers", at = @At("HEAD"))
    private static void aeronautics$registerLevititeLayers(final ImmutableList.Builder<RenderType> builder,
                                                           final CallbackInfo ci) {
        builder.add(AeroRenderTypes.levitite(), AeroRenderTypes.levititeGhosts());
    }

    @Inject(method = "setBlockLayers", at = @At("TAIL"))
    private static void aeronautics$indexBlockLayers(final ImmutableList.Builder<RenderType> builder,
                                                     final CallbackInfo ci) {
        // Forge assigns IDs to the vanilla layers in RenderType's static initializer.
        final List<RenderType> indexedLayers = new ArrayList<>(BLOCK_LAYERS);
        indexedLayers.sort(Comparator.comparingInt(layer -> layer.getChunkLayerId() < 0
                ? Integer.MAX_VALUE : layer.getChunkLayerId()));
        for (int id = 0; id < indexedLayers.size(); id++) {
            final RenderType layer = indexedLayers.get(id);
            if (layer.getChunkLayerId() < 0) {
                ((RenderTypeAccessor) layer).aeronautics$setChunkLayerId(id);
            }
        }
        BLOCK_LAYERS = List.copyOf(indexedLayers);
    }
}
