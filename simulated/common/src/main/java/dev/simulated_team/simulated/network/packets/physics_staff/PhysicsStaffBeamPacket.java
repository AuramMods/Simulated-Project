package dev.simulated_team.simulated.network.packets.physics_staff;

import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.api.SubLevelHelper;
import dev.ryanhcode.sable.companion.math.JOMLConversion;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.SimulatedClient;
import dev.simulated_team.simulated.util.SimCodecUtil;
import dev.simulated_team.simulated.network.ClientPacketContext;
import io.netty.buffer.ByteBuf;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.world.level.Level;
import org.joml.Vector3d;

import java.util.UUID;

public class PhysicsStaffBeamPacket implements SimPacket {

    public static final PacketCodec<ByteBuf, PhysicsStaffBeamPacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.UUID, packet -> packet.uuid,
            SimCodecUtil.STREAM_VECTOR3D, packet -> packet.start,
            SimCodecUtil.STREAM_VECTOR3D, packet -> packet.end,
            PhysicsStaffBeamPacket::new
    );
    public static Type<PhysicsStaffBeamPacket> TYPE = new Type<>(Simulated.path("physics_staff_beam"), PhysicsStaffBeamPacket.class);
    private final UUID uuid;
    private final Vector3d start;
    private final Vector3d end;

    public PhysicsStaffBeamPacket(final UUID uuid, final Vector3d start, final Vector3d end) {
        this.uuid = uuid;
        this.start = start;
        this.end = end;
    }

    @Override
    public Type<? extends SimPacket> type() {
        return TYPE;
    }

    public void handle(final ClientPacketContext context) {
        final Level level = context.level();

        SimulatedClient.PHYSICS_STAFF_CLIENT_HANDLER.updateBeam(level,
                this.uuid,
                Sable.HELPER.projectOutOfSubLevel(level, JOMLConversion.toMojang(this.start)),
                JOMLConversion.toMojang(this.end));
    }
}
