package dev.simulated_team.simulated.network;

import java.util.function.BiConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;

public record ClientPacketContext(LocalPlayer player, ClientLevel level) {
    static <T extends SimPacket> void handle(T packet, BiConsumer<T, ClientPacketContext> handler) {
        Minecraft client = Minecraft.getInstance();
        if (client.player != null && client.level != null) {
            handler.accept(packet, new ClientPacketContext(client.player, client.level));
        }
    }
}
