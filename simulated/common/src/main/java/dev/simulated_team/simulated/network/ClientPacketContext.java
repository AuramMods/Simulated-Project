package dev.simulated_team.simulated.network;

import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

public record ClientPacketContext(Player player, Level level) {}
