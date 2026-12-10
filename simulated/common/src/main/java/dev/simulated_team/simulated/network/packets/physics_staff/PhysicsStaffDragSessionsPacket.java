package dev.simulated_team.simulated.network.packets.physics_staff;

import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.SimulatedClient;
import dev.simulated_team.simulated.util.SimCodecUtil;
import dev.simulated_team.simulated.network.ClientPacketContext;
import net.createmod.catnip.data.Pair;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.FriendlyByteBuf;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.Level;
import org.joml.Vector3d;

import java.util.List;
import java.util.UUID;

public record PhysicsStaffDragSessionsPacket(ResourceKey<Level> dimension, List<Pair<UUID, Vector3d>> sessions) implements SimPacket {
    public static Type<PhysicsStaffDragSessionsPacket> TYPE = new Type<>(Simulated.path("physics_staff_drag_sessions"), PhysicsStaffDragSessionsPacket.class);

    public static final PacketCodec<FriendlyByteBuf, PhysicsStaffDragSessionsPacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.resourceKey(Registries.DIMENSION), i -> i.dimension,
            PacketCodec.composite(
                    PacketBufferCodecs.UUID, Pair<UUID, Vector3d>::getFirst,
                    SimCodecUtil.STREAM_VECTOR3D, Pair<UUID, Vector3d>::getSecond,
                    Pair::of).apply(PacketBufferCodecs.list()), i -> i.sessions,
            PhysicsStaffDragSessionsPacket::new
    );

    @Override
    public Type<? extends SimPacket> type() {
        return TYPE;
    }

    public void handle(final ClientPacketContext context) {
        SimulatedClient.PHYSICS_STAFF_CLIENT_HANDLER.setServerDragSessions(this.dimension, this.sessions);
    }
}
