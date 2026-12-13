package dev.simulated_team.simulated.neoforge.mixin.compatibility;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.sublevel.SubLevel;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;

@Mixin(ClientLevel.class)
abstract class ContraptionBlockSoundMixin {
    @WrapMethod(method = "playSound(DDDLnet/minecraft/sounds/SoundEvent;Lnet/minecraft/sounds/SoundSource;FFZJ)V")
    private void simulated$playBlockSound(double x, double y, double z, SoundEvent sound, SoundSource source,
                                          float volume, float pitch, boolean distanceDelay, long seed, Operation<Void> original) {
        if (source == SoundSource.BLOCKS) {
            // Flerovium culls distant sounds here, before Sable's SoundEngine projection.
            SubLevel body = Sable.HELPER.getContaining((ClientLevel) (Object) this, x, z);
            if (body != null) {
                Vec3 position = body.logicalPose().transformPosition(new Vec3(x, y, z));
                x = position.x;
                y = position.y;
                z = position.z;
            }
        }
        original.call(x, y, z, sound, source, volume, pitch, distanceDelay, seed);
    }
}
