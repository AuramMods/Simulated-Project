package dev.simulated_team.simulated.network.packets;

import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.blocks.altitude_sensor.AltitudeSensorBlockEntity;
import dev.simulated_team.simulated.network.packets.helpers.SimBlockEntityConfigurationPacket;
import io.netty.buffer.ByteBuf;
import net.minecraft.core.BlockPos;
import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import org.jetbrains.annotations.NotNull;

public class ConfigureAltitudeSensorPacket extends SimBlockEntityConfigurationPacket<AltitudeSensorBlockEntity> {
    public static final Type<ConfigureAltitudeSensorPacket> TYPE = new Type<>(Simulated.path("configure_altitude_sensor"), ConfigureAltitudeSensorPacket.class);
    public static final PacketCodec<ByteBuf, ConfigureAltitudeSensorPacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.BLOCK_POS, SimBlockEntityConfigurationPacket::getPos,
            PacketBufferCodecs.FLOAT, ConfigureAltitudeSensorPacket::highSignal,
            PacketBufferCodecs.FLOAT, ConfigureAltitudeSensorPacket::lowSignal,
            ConfigureAltitudeSensorPacket::new
    );

    private final float highSignal;
    private final float lowSignal;

    public ConfigureAltitudeSensorPacket(final BlockPos pos, final float highSignal, final float lowSignal) {
        super(pos);
        this.highSignal = Mth.clamp(highSignal, 0.0f, 1.0f);
        this.lowSignal = Mth.clamp(lowSignal, 0.0f, 1.0f);
    }

    private float lowSignal() {
        return this.lowSignal;
    }

    private float highSignal() {
        return this.highSignal;
    }

    @Override
    protected Class<AltitudeSensorBlockEntity> blockEntityClass() {
        return AltitudeSensorBlockEntity.class;
    }

    @Override
    public @NotNull Type<? extends SimPacket> type() {
        return TYPE;
    }

    @Override
    protected void applySettings(final ServerPlayer serverPlayer, final AltitudeSensorBlockEntity be) {
        if (be != null) {
            final AltitudeSensorBlockEntity abe = be;
            abe.highSignal = this.highSignal;
            abe.lowSignal = this.lowSignal;

            abe.notifyUpdate();
        }
    }
}
