package dev.ryanhcode.offroad.index;

import com.simibubi.create.AllBlocks;
import dev.ryanhcode.offroad.Offroad;
import dev.ryanhcode.offroad.content.components.TireLike;
import dev.simulated_team.simulated.util.StackDataKey;
import java.util.Map;
import net.minecraft.world.item.Item;

public final class OffroadDataComponents {
    public static final StackDataKey<TireLike> TIRE = new StackDataKey<>(Offroad.path("tire"),
            () -> TireLike.CODEC, stack -> DefaultTires.BY_ITEM.get(stack.getItem()));

    private OffroadDataComponents() {}

    private static class DefaultTires {
        static final Map<Item, TireLike> BY_ITEM = Map.of(
                OffroadItems.SMALL_TIRE.get(), TireLike.SMALL_TIRE,
                OffroadItems.TIRE.get(), TireLike.TIRE,
                OffroadItems.LARGE_TIRE.get(), TireLike.LARGE_TIRE,
                OffroadItems.MONSTROUS_TIRE.get(), TireLike.MONSTROUS_TIRE,
                OffroadBlocks.ROCK_CUTTER_BLOCK.asItem(), TireLike.ROCKCUTTING_WHEEL,
                AllBlocks.FLYWHEEL.asItem(), TireLike.FLYWHEEL,
                AllBlocks.LARGE_WATER_WHEEL.asItem(), TireLike.LARGE_WATER_WHEEL,
                AllBlocks.CRUSHING_WHEEL.asItem(), TireLike.CRUSHING_WHEEL,
                AllBlocks.WATER_WHEEL.asItem(), TireLike.WATER_WHEEL,
                AllBlocks.MECHANICAL_ROLLER.asItem(), TireLike.MECHANICAL_ROLLER);
    }
}
