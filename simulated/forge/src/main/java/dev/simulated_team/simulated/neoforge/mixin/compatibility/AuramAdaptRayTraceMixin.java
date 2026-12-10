package dev.simulated_team.simulated.neoforge.mixin.compatibility;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import dev.ryanhcode.sable.Sable;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

@Pseudo
@Mixin(targets = "art.arcane.adapt.mod.platform.world.ModWorldRef", remap = false)
abstract class AuramAdaptRayTraceMixin {
    @Shadow @Final
    private ServerLevel level;

    @ModifyExpressionValue(method = "rayTrace", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/phys/BlockHitResult;m_82450_()Lnet/minecraft/world/phys/Vec3;"))
    private Vec3 simulated$projectBlockHit(final Vec3 hitLocation) {
        // Adapt measures its ray in world coordinates. Sable keeps the block hit in plot coordinates.
        return Sable.HELPER.projectOutOfSubLevel(this.level, hitLocation);
    }
}
