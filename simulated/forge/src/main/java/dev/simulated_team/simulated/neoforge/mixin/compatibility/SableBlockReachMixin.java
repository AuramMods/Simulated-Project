package dev.simulated_team.simulated.neoforge.mixin.compatibility;

import com.mojang.authlib.GameProfile;
import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.sublevel.SubLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.ForgeMod;
import org.spongepowered.asm.mixin.Mixin;

@Mixin(ServerPlayer.class)
abstract class SableBlockReachMixin extends Player {
    protected SableBlockReachMixin(final Level level, final BlockPos pos, final float yaw, final GameProfile profile) {
        super(level, pos, yaw, profile);
    }

    @Override
    public boolean canReachRaw(final BlockPos pos, final double padding) {
        if (super.canReachRaw(pos, padding)) {
            return true;
        }
        final SubLevel subLevel = Sable.HELPER.getContaining(this.level(), pos);
        if (subLevel == null) {
            return false;
        }
        // Forge's default raw check skips Player.canReach, including Sable's override.
        final double reach = this.getAttributeValue(ForgeMod.BLOCK_REACH.get()) + padding;
        final Vec3 center = subLevel.logicalPose().transformPosition(Vec3.atCenterOf(pos));
        return this.getEyePosition().distanceToSqr(center) <= reach * reach;
    }
}
