package dev.simulated_team.simulated.network.packets;

import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.util.Observable;
import dev.simulated_team.simulated.network.ServerPacketContext;
import io.netty.buffer.ByteBuf;
import net.minecraft.core.BlockPos;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.NotNull;

public record BlockEntityObservedPacket(BlockPos pos) implements SimPacket {

    public static Type<BlockEntityObservedPacket> TYPE = new Type<>(Simulated.path("be_observed"), BlockEntityObservedPacket.class);
    public static PacketCodec<ByteBuf, BlockEntityObservedPacket> CODEC = PacketBufferCodecs.BLOCK_POS.map(BlockEntityObservedPacket::new, BlockEntityObservedPacket::pos);

    @Override
    public @NotNull Type<? extends SimPacket> type() {
        return TYPE;
    }

    public void handle(final ServerPacketContext context) {
        final Level level = context.level();
        final ServerPlayer player = context.player();

        // More than 4 blocks + interaction range is way too far to observe a block
        if (!context.canReach(this.pos, 4.0)) {
            return;
        }

        if (level.getBlockEntity(this.pos) instanceof final Observable observable) {
            observable.onObserved(player);
        }
    }
}
