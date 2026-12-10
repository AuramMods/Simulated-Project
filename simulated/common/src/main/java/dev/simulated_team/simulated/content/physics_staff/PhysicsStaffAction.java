package dev.simulated_team.simulated.content.physics_staff;

import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import io.netty.buffer.ByteBuf;
import dev.simulated_team.simulated.network.codec.PacketCodec;

/**
 * An action the player can complete using the physics staff
 */
public enum PhysicsStaffAction {
    STOP_DRAG,
    LOCK,
    START_DRAG;

    public static final PacketCodec<ByteBuf, PhysicsStaffAction> STREAM_CODEC = PacketBufferCodecs.ofEnum(PhysicsStaffAction.class);
}
