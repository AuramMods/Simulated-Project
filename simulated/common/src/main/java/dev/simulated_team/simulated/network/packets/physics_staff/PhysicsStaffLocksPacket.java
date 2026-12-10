package dev.simulated_team.simulated.network.packets.physics_staff;

import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.SimulatedClient;
import dev.simulated_team.simulated.network.ClientPacketContext;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.FriendlyByteBuf;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.Level;

import java.util.Collection;
import java.util.List;
import java.util.UUID;

public class PhysicsStaffLocksPacket implements SimPacket {

    public static Type<PhysicsStaffLocksPacket> TYPE = new Type<>(Simulated.path("physics_staff_locks"), PhysicsStaffLocksPacket.class);

    public static final PacketCodec<FriendlyByteBuf, PhysicsStaffLocksPacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.resourceKey(Registries.DIMENSION), packet -> packet.dimension,
            PacketBufferCodecs.UUID.apply(PacketBufferCodecs.list()), packet -> packet.locks,
            PhysicsStaffLocksPacket::new
    );

    protected final List<UUID> locks;
    private final ResourceKey<Level> dimension;

    public PhysicsStaffLocksPacket(final ResourceKey<Level> dimension, final Collection<UUID> locks) {
        this.dimension = dimension;
        this.locks = new ObjectArrayList<>(locks);
    }

    @Override
    public Type<? extends SimPacket> type() {
        return TYPE;
    }

    public void handle(final ClientPacketContext context) {
        SimulatedClient.PHYSICS_STAFF_CLIENT_HANDLER.setLocks(this.dimension, this.locks);
    }
}
