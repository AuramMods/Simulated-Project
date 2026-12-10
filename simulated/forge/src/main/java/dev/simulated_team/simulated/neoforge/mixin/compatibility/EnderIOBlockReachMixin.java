package dev.simulated_team.simulated.neoforge.mixin.compatibility;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import dev.ryanhcode.sable.Sable;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(value = Player.class, priority = 1100)
abstract class EnderIOBlockReachMixin {
    @ModifyExpressionValue(method = "enderio$canReachBlock", remap = false, require = 0, at = {
            @At(value = "INVOKE", target = "Lnet/minecraft/world/phys/Vec3;m_82512_(Lnet/minecraft/core/Vec3i;)Lnet/minecraft/world/phys/Vec3;", remap = false),
            @At(value = "INVOKE", target = "Lnet/minecraft/world/phys/Vec3;atCenterOf(Lnet/minecraft/core/Vec3i;)Lnet/minecraft/world/phys/Vec3;", remap = false)
    })
    private Vec3 simulated$projectEnderIOBlockCenter(final Vec3 center) {
        final Player player = (Player) (Object) this;
        return Sable.HELPER.projectOutOfSubLevel(player.level(), center);
    }
}
