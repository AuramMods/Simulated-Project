package dev.simulated_team.simulated.network;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;

public record ServerPacketContext(ServerPlayer player) {
    public ServerLevel level() {
        return player.serverLevel();
    }

    public void disconnect(Component reason) {
        player.connection.disconnect(reason);
    }
}
