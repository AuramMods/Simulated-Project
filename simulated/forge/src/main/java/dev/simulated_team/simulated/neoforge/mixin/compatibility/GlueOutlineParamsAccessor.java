package dev.simulated_team.simulated.neoforge.mixin.compatibility;

import net.createmod.catnip.outliner.Outline;
import net.createmod.catnip.render.BindableTexture;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(value = Outline.OutlineParams.class, remap = false)
public interface GlueOutlineParamsAccessor {
    @Accessor("faceTexture")
    BindableTexture simulated$getFaceTexture();
}
