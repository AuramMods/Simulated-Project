package dev.simulated_team.simulated.network.packets;

import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.blocks.physics_assembler.PhysicsAssemblerBlockEntity;
import dev.simulated_team.simulated.index.SimStats;
import dev.simulated_team.simulated.network.ServerPacketContext;
import io.netty.buffer.ByteBuf;
import net.minecraft.core.BlockPos;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;

public record AssemblePacket(BlockPos pos) implements SimPacket {
    public static final Type<AssemblePacket> TYPE = new Type<>(Simulated.path("assemble"), AssemblePacket.class);

    public static final PacketCodec<ByteBuf, AssemblePacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.BLOCK_POS, packet -> packet.pos,
            AssemblePacket::new);

    @Override
    public Type<AssemblePacket> type() {
        return TYPE;
    }

    public void handle(final ServerPacketContext context) {
        final ServerPlayer player = context.player();
        final ServerLevel level = player.serverLevel();

        if (player.canReach(this.pos, 4) &&
                level.getBlockEntity(this.pos) instanceof final PhysicsAssemblerBlockEntity assembler) {
            assembler.assembleOrDisassemble();
            SimStats.INTERACT_WITH_ASSEMBLER.awardTo(context.player());
        }
    }
}
