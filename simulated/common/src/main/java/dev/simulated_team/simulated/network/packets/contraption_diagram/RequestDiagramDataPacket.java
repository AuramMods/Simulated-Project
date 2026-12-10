package dev.simulated_team.simulated.network.packets.contraption_diagram;

import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.ryanhcode.sable.api.sublevel.SubLevelContainer;
import dev.ryanhcode.sable.sublevel.ServerSubLevel;
import dev.ryanhcode.sable.sublevel.SubLevel;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.entities.diagram.DiagramEntity;
import dev.simulated_team.simulated.network.ServerPacketContext;
import net.minecraft.network.FriendlyByteBuf;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;

import java.util.UUID;

public record RequestDiagramDataPacket(UUID subLevel) implements SimPacket {

    public static Type<RequestDiagramDataPacket> TYPE = new Type<>(Simulated.path("request_diagram_data"), RequestDiagramDataPacket.class);

    public static PacketCodec<FriendlyByteBuf, RequestDiagramDataPacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.UUID, RequestDiagramDataPacket::subLevel,
            RequestDiagramDataPacket::new);

    public void handle(final ServerPacketContext context) {
        final ServerPlayer player = context.player();
        final Level level = player.level();

        final SubLevelContainer container = SubLevelContainer.getContainer(level);
        assert container != null;

        final SubLevel subLevel = container.getSubLevel(this.subLevel);

        if (subLevel instanceof final ServerSubLevel serverSubLevel) {
            DiagramEntity.queueDiagramDataFor(serverSubLevel, player);
        }
    }

    @Override
    public Type<? extends SimPacket> type() {
        return TYPE;
    }
}
