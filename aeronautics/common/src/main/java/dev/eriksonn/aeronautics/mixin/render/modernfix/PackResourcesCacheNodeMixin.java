package dev.eriksonn.aeronautics.mixin.render.modernfix;

import net.minecraft.server.packs.PackResources;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.nio.file.Path;
import java.util.Map;

@Pseudo
@Mixin(targets = "org.embeddedt.modernfix.resources.PackResourcesCacheEngine$Node", remap = false)
public abstract class PackResourcesCacheNodeMixin {
    @Shadow private Map<String, ?> children;

    @Shadow
    abstract void collectResources(String namespace, Path basePath, String[] components, int index,
                                   int maxDepth, PackResources.ResourceOutput output);

    @Inject(method = "collectResources", at = @At("HEAD"), cancellable = true)
    private void aeronautics$listNamespaceRoot(final String namespace, final Path basePath,
                                                final String[] components, final int index, final int maxDepth,
                                                final PackResources.ResourceOutput output, final CallbackInfo ci) {
        if (index == 0 && components.length == 1 && components[0].isEmpty() && maxDepth >= 0) {
            // An empty directory means the entire namespace. The normal traversal expects a child name.
            for (final String child : this.children.keySet()) {
                this.collectResources(namespace, basePath, new String[]{child}, 0, 1, output);
            }
            ci.cancel();
        }
    }
}
