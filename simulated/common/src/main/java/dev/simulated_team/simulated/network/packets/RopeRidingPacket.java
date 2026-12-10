package dev.simulated_team.simulated.network.packets;

import com.simibubi.create.content.kinetics.chainConveyor.ServerChainConveyorHandler;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.network.ServerPacketContext;
import net.minecraft.network.FriendlyByteBuf;
import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerPlayer;

import java.util.UUID;

public record RopeRidingPacket(UUID uuid, boolean stop) implements SimPacket {
    public static Type<RopeRidingPacket> TYPE = new Type<>(Simulated.path("ride_rope"), RopeRidingPacket.class);

    public static PacketCodec<FriendlyByteBuf, RopeRidingPacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.UUID, RopeRidingPacket::uuid,
            PacketBufferCodecs.BOOL, RopeRidingPacket::stop,
            RopeRidingPacket::new
    );

    @Override
    public Type<? extends SimPacket> type() {
        return TYPE;
    }

    public void handle(final ServerPacketContext ctx) {
        final ServerPlayer player = ctx.player();

        player.connection.aboveGroundTickCount = 0;
        player.connection.aboveGroundVehicleTickCount = 0;
        player.fallDistance = 0.0f;

        if (this.stop) {
            ServerChainConveyorHandler.handleStopRidingPacket(player);
        } else {
            ServerChainConveyorHandler.handleTTLPacket(player);
        }
    }
}
