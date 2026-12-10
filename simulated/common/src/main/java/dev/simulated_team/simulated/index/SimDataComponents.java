package dev.simulated_team.simulated.index;

import com.mojang.serialization.Codec;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.blocks.nav_table.navigation_target.NavigationTarget;
import dev.simulated_team.simulated.registrate.SimulatedRegistrate;
import dev.simulated_team.simulated.util.StackDataKey;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.UUIDUtil;

public final class SimDataComponents {
    public static final StackDataKey<BlockPos> ROPE_FIRST_CONNECTION =
            new StackDataKey<>(Simulated.path("rope_first_connection"), BlockPos.CODEC);
    public static final StackDataKey<UUID> LODESTONE_COMPASS_SUBLEVEL_TRACKER =
            new StackDataKey<>(Simulated.path("lodestone_compass_tracker"), UUIDUtil.CODEC);
    public static final StackDataKey<UUID> COMPASS_PLACER_UUID =
            new StackDataKey<>(Simulated.path("compass_placer"), UUIDUtil.STRING_CODEC);
    public static final StackDataKey<GlobalPos> LAST_PLAYER_DEATH_LOCATION =
            new StackDataKey<>(Simulated.path("last_player_death_location"), GlobalPos.CODEC);
    public static final StackDataKey<NavigationTarget> TARGET =
            new StackDataKey<>(Simulated.path("target"), () -> SimRegistries.NAVIGATION_TARGET.byNameCodec(),
                    SimulatedRegistrate::navigationTargetFor);
    public static final StackDataKey<Float> BOUNCINESS =
            new StackDataKey<>(Simulated.path("bounciness"), () -> Codec.FLOAT,
                    stack -> stack.is(SimItems.SPRING.get()) ? 1.0F : null);

    private SimDataComponents() {}
}
