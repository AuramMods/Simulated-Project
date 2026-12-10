package dev.simulated_team.simulated.network.packets;

import net.minecraft.util.Mth;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.blocks.steering_wheel.SteeringWheelBlockEntity;
import dev.simulated_team.simulated.data.advancements.SimAdvancements;
import dev.simulated_team.simulated.index.SimStats;
import dev.simulated_team.simulated.network.ServerPacketContext;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerPlayer;

public record SteeringWheelPacket(boolean shouldStop, float targetAngle, BlockPos pos) implements SimPacket {

    public static Type<SteeringWheelPacket> TYPE = new Type<>(Simulated.path("steering_wheel_update"), SteeringWheelPacket.class);

    public static PacketCodec <FriendlyByteBuf, SteeringWheelPacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.BOOL, SteeringWheelPacket::shouldStop,
            PacketBufferCodecs.FLOAT, SteeringWheelPacket::targetAngle,
            PacketBufferCodecs.BLOCK_POS, SteeringWheelPacket::pos,
            SteeringWheelPacket::new);

    public void handle(final ServerPacketContext context) {
        final ServerPlayer player = context.player();

        if (context.canReach(this.pos, 4) &&
                player.level().getBlockEntity(this.pos) instanceof final SteeringWheelBlockEntity be) {
            be.targetAngleToUpdate = Mth.clamp(this.targetAngle(), -be.angleInput.getValue(), be.angleInput.getValue());

            if (this.shouldStop()) {
                be.stopHolding();
            } else {
                be.startHolding();
                SimStats.INTERACT_WITH_STEERING_WHEEL.awardTo(player);
                SimAdvancements.UNPOWERED_STEERING.awardTo(player);
            }
        }
    }

    @Override
    public Type<? extends SimPacket> type() {
        return TYPE;
    }
}
