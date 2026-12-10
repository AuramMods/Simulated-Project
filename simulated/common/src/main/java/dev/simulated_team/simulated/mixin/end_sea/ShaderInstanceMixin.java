package dev.simulated_team.simulated.mixin.end_sea;

import com.mojang.blaze3d.shaders.Uniform;
import net.minecraft.client.renderer.ShaderInstance;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.util.List;

@Mixin(ShaderInstance.class)
public class ShaderInstanceMixin {
    @Shadow @Final private List<Uniform> uniforms;

    @Shadow public int getId() {
        throw new AssertionError();
    }

    @Inject(method = "updateLocations", at = @At("HEAD"))
    private void simulated$registerEndSeaUniforms(final CallbackInfo ci) {
        this.simulated$registerFloatUniform("EndSeaCameraY", 1);
        this.simulated$registerFloatUniform("SimulatedEndSeaUp", 3);
    }

    @Unique
    private void simulated$registerFloatUniform(final String name, final int count) {
        if (Uniform.glGetUniformLocation(this.getId(), name) >= 0) {
            this.uniforms.add(new Uniform(name, Uniform.getTypeFromString("float") + count - 1, count,
                    (ShaderInstance) (Object) this));
        }
    }
}
