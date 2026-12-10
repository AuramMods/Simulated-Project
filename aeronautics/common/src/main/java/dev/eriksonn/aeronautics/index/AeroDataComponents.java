package dev.eriksonn.aeronautics.index;

import dev.eriksonn.aeronautics.Aeronautics;
import dev.eriksonn.aeronautics.content.components.Converter;
import dev.eriksonn.aeronautics.content.components.Levitating;
import dev.simulated_team.simulated.util.StackDataKey;
import net.minecraft.world.item.ItemStack;
import org.jetbrains.annotations.Nullable;

public final class AeroDataComponents {
    public static final StackDataKey<Levitating> LEVITATING = new StackDataKey<>(Aeronautics.path("levitating"),
            () -> Levitating.CODEC, AeroDataComponents::defaultLevitation);
    public static final StackDataKey<Converter> CONVERTER =
            new StackDataKey<>(Aeronautics.path("converter"), Converter.CODEC);

    private AeroDataComponents() {}

    private static @Nullable Levitating defaultLevitation(ItemStack stack) {
        if (stack.is(AeroItems.MUSIC_DISC_CLOUD_SKIPPER.get())) {
            return Levitating.DEFAULT;
        }
        if (stack.is(AeroItems.ENDSTONE_POWDER.get())) {
            return Levitating.END_STONE;
        }
        if (stack.is(AeroBlocks.LEVITITE.asItem())) {
            return Levitating.LEVITITE;
        }
        if (stack.is(AeroBlocks.PEARLESCENT_LEVITITE.asItem())) {
            return Levitating.PEARLESCENT_LEVITITE;
        }
        return null;
    }
}
