package dev.simulated_team.simulated.network.packets.physics_staff;

import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.ryanhcode.sable.companion.math.JOMLConversion;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.physics_staff.PhysicsStaffAction;
import dev.simulated_team.simulated.content.physics_staff.PhysicsStaffServerHandler;
import dev.simulated_team.simulated.index.SimItems;
import dev.simulated_team.simulated.util.SimCodecUtil;
import dev.simulated_team.simulated.network.ServerPacketContext;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.chat.Component;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.PacketChannel;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ChunkPos;
import org.joml.Vector3d;
import org.joml.Vector3dc;

import java.util.UUID;

public class PhysicsStaffActionPacket implements SimPacket {

    public static SimPacket.Type<PhysicsStaffActionPacket> TYPE = new SimPacket.Type<>(Simulated.path("physics_staff_action"), PhysicsStaffActionPacket.class);

    public static final PacketCodec<FriendlyByteBuf, PhysicsStaffActionPacket> CODEC = PacketCodec.composite(
            PhysicsStaffAction.STREAM_CODEC, packet -> packet.action,
            PacketBufferCodecs.UUID, packet -> packet.subLevel,
            SimCodecUtil.STREAM_VECTOR3D, packet -> packet.location,
            PhysicsStaffActionPacket::new
    );

    protected final PhysicsStaffAction action;
    protected final UUID subLevel;
    protected final Vector3d location;

    public PhysicsStaffActionPacket(final PhysicsStaffAction action, final UUID subLevel, final Vector3dc location) {
        this.action = action;
        this.subLevel = subLevel;
        this.location = new Vector3d(location);
    }

    @Override
    public SimPacket.Type<? extends SimPacket> type() {
        return TYPE;
    }

    public void handle(final ServerPacketContext context) {
        final ServerLevel level = (ServerLevel) context.level();
        final Player player = context.player();

        if (!validateWorthyness(context, player)) {
            return;
        }

        if (this.action == PhysicsStaffAction.LOCK) {
            PhysicsStaffServerHandler.get(level).toggleLock(this.subLevel);
        }

        if (this.action == PhysicsStaffAction.STOP_DRAG) {
            PhysicsStaffServerHandler.get(level).stopDragging(player.getUUID());
        }

        if (this.action == PhysicsStaffAction.LOCK) {
            final Vector3d beamStart = JOMLConversion.toJOML(player.getEyePosition());
            final Vector3d beamEnd = new Vector3d(this.location);

            final ChunkPos chunk = new ChunkPos(BlockPos.containing(this.location.x(), this.location.y(), this.location.z()));
            final PhysicsStaffBeamPacket beamPacket = new PhysicsStaffBeamPacket(player.getUUID(), beamStart, beamEnd);

            for (final ServerPlayer otherPlayer : level.getChunkSource().chunkMap.getPlayers(chunk, false)) {
                if (otherPlayer == player) {
                    continue;
                }
                PacketChannel.player(otherPlayer).sendPacket(beamPacket);
            }
        }
    }

    public static boolean validateWorthyness(final ServerPacketContext context, final Player player) {
        if (!player.getMainHandItem().is(SimItems.PHYSICS_STAFF.get()) &&
                !player.getOffhandItem().is(SimItems.PHYSICS_STAFF.get())) {
            context.disconnect(Component.literal("Invalid packet"));
            return false;
        }
        return true;
    }
}
