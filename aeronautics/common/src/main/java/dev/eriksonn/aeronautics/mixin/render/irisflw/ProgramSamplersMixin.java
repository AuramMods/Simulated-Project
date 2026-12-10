package dev.eriksonn.aeronautics.mixin.render.irisflw;

import dev.engine_room.flywheel.backend.Samplers;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

import java.util.HashSet;
import java.util.Set;

@Pseudo
@Mixin(targets = "net.irisshaders.iris.gl.program.ProgramSamplers", remap = false)
public class ProgramSamplersMixin {
    @ModifyVariable(method = "builder", at = @At("HEAD"), argsOnly = true)
    private static Set<Integer> aeronautics$reserveInstanceBuffer(final Set<Integer> reservedTextureUnits) {
        // IrisFLW reserves Flywheel's light buffers. The instance buffer also has a fixed unit,
        // which Oculus can otherwise assign to AuramBliss's normal map.
        final Set<Integer> reservedUnits = new HashSet<>(reservedTextureUnits);
        reservedUnits.add(Samplers.INSTANCE_BUFFER.number);
        return reservedUnits;
    }
}
