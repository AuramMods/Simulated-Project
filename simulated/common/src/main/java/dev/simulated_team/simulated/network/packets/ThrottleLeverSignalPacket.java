package dev.simulated_team.simulated.network.packets;

import net.minecraft.util.Mth;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.blocks.throttle_lever.ThrottleLeverBlockEntity;
import dev.simulated_team.simulated.util.hold_interaction.BlockHoldInteraction;
import dev.simulated_team.simulated.network.ServerPacketContext;
import io.netty.buffer.ByteBuf;
import net.minecraft.core.BlockPos;
import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;

public record ThrottleLeverSignalPacket(BlockPos pos, int signal) implements SimPacket {
    public static final Type<ThrottleLeverSignalPacket> TYPE = new Type<>(Simulated.path("throttle_lever_signal"), ThrottleLeverSignalPacket.class);
    public static final PacketCodec<ByteBuf, ThrottleLeverSignalPacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.BLOCK_POS, ThrottleLeverSignalPacket::pos,
            PacketBufferCodecs.INT, ThrottleLeverSignalPacket::signal,
            ThrottleLeverSignalPacket::new
    );

    @Override
    public Type<ThrottleLeverSignalPacket> type() {
        return TYPE;
    }

    public void handle(final ServerPacketContext context) {
        final ServerPlayer player = context.player();
        final ServerLevel level = (ServerLevel) player.level();

        if (BlockHoldInteraction.inInteractionRange(player, this.pos.getCenter(), 4) &&
                level.getBlockEntity(this.pos) instanceof final ThrottleLeverBlockEntity throttleLever) {
            throttleLever.setSignal(Mth.clamp(this.signal, 0, 15));
        }
    }
}
