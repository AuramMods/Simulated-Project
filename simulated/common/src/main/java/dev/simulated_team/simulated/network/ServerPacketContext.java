package dev.simulated_team.simulated.network;

import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.sublevel.SubLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

public record ServerPacketContext(ServerPlayer player) {
    public ServerLevel level() {
        return player.serverLevel();
    }

    public boolean canReach(final BlockPos pos, final double padding) {
        final SubLevel subLevel = Sable.HELPER.getContaining(this.level(), pos);
        if (subLevel == null) {
            return this.player.canReach(pos, padding);
        }

        // Ender IO's Forge reach override measures the stored plot coordinates directly.
        final Vec3 localEye = subLevel.logicalPose().transformPositionInverse(this.player.getEyePosition());
        final double reach = this.player.getBlockReach() + padding;
        return new AABB(pos).distanceToSqr(localEye) < reach * reach;
    }

    public void disconnect(Component reason) {
        player.connection.disconnect(reason);
    }
}
