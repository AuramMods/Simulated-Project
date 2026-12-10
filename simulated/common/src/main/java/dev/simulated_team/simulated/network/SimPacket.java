package dev.simulated_team.simulated.network;

import net.minecraft.resources.ResourceLocation;

public interface SimPacket {
    Type<? extends SimPacket> type();

    record Type<T extends SimPacket>(ResourceLocation id, Class<T> packetClass) {}
}
