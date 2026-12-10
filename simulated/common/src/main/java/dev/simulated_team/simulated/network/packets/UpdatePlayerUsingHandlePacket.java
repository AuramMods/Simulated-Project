package dev.simulated_team.simulated.network.packets;

import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.blocks.handle.HandleBlockEntity;
import dev.simulated_team.simulated.content.blocks.handle.ServerHandleHoldingHandler;
import dev.simulated_team.simulated.data.advancements.SimAdvancements;
import dev.simulated_team.simulated.network.ServerPacketContext;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;

public record UpdatePlayerUsingHandlePacket(float desiredRange, boolean remove, BlockPos interactionPos) implements SimPacket {

    public static PacketCodec<FriendlyByteBuf, UpdatePlayerUsingHandlePacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.FLOAT, UpdatePlayerUsingHandlePacket::desiredRange,
            PacketBufferCodecs.BOOL, UpdatePlayerUsingHandlePacket::remove,
            PacketBufferCodecs.BLOCK_POS, UpdatePlayerUsingHandlePacket::interactionPos,
            UpdatePlayerUsingHandlePacket::new);

    public static Type<UpdatePlayerUsingHandlePacket> TYPE = new Type<>(Simulated.path("update_player_handle"), UpdatePlayerUsingHandlePacket.class);

    @Override
    public Type<? extends SimPacket> type() {
        return TYPE;
    }

    public void handle(final ServerPacketContext ctx) {
        final ServerPlayer player = ctx.player();
        final Level level = ctx.level();

        if (!level.isLoaded(this.interactionPos)) {
            return;
        }

        final BlockEntity be = level.getBlockEntity(this.interactionPos);

        if (this.remove) {
            ServerHandleHoldingHandler.stopHolding(player);
        }

        if (be instanceof final HandleBlockEntity hbe) {
            if (this.remove) {
                hbe.stopGrabbingServer(player.getUUID());
            } else {
                ServerHandleHoldingHandler.startHolding(player);
                hbe.startGrabbingServer(player.getUUID(), this.desiredRange);

                SimAdvancements.GET_A_GRIP.awardTo(player);
                if (player.fallDistance > 64) {
                    SimAdvancements.GOT_A_GRIP.awardTo(player);
                }
            }
        }
    }
}
