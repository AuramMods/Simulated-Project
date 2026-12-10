package dev.simulated_team.simulated.network.packets;

import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.blocks.redstone.modulating_receiver.ModulatingLinkedReceiverBlockEntity;
import dev.simulated_team.simulated.network.packets.helpers.SimBlockEntityConfigurationPacket;
import io.netty.buffer.ByteBuf;
import net.minecraft.core.BlockPos;
import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerPlayer;
import org.jetbrains.annotations.NotNull;

public class ConfigureModulatingLinkedRecieverPacket extends SimBlockEntityConfigurationPacket<ModulatingLinkedReceiverBlockEntity> {
    public static final Type<ConfigureModulatingLinkedRecieverPacket> TYPE = new Type<>(Simulated.path("configure_modulating_linked_reciever"), ConfigureModulatingLinkedRecieverPacket.class);
    public static final PacketCodec<ByteBuf, ConfigureModulatingLinkedRecieverPacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.BLOCK_POS, SimBlockEntityConfigurationPacket::getPos,
            PacketBufferCodecs.INT, ConfigureModulatingLinkedRecieverPacket::getMinRange,
            PacketBufferCodecs.INT, ConfigureModulatingLinkedRecieverPacket::getMaxRange,
            ConfigureModulatingLinkedRecieverPacket::new);

    private final int minRange;
    private final int maxRange;

    public ConfigureModulatingLinkedRecieverPacket(final BlockPos pos, final int minRange, final int maxRange) {
        super(pos);
        this.minRange = minRange;
        this.maxRange = maxRange;
    }

    public int getMinRange() {
        return this.minRange;
    }

    public int getMaxRange() {
        return this.maxRange;
    }

    @Override
    protected Class<ModulatingLinkedReceiverBlockEntity> blockEntityClass() {
        return ModulatingLinkedReceiverBlockEntity.class;
    }

    @Override
    public @NotNull Type<? extends SimPacket> type() {
        return TYPE;
    }

    @Override
    protected void applySettings(final ServerPlayer serverPlayer, final ModulatingLinkedReceiverBlockEntity be) {
        if (be != null) {
            final ModulatingLinkedReceiverBlockEntity abe = be;
            abe.minRange = this.minRange;
            abe.maxRange = this.maxRange;

            abe.notifyUpdate();
        }
    }
}
