package dev.simulated_team.simulated.neoforge.service;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BiFunction;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.common.capabilities.ICapabilityProvider;
import net.minecraftforge.common.util.LazyOptional;
import net.minecraftforge.event.AttachCapabilitiesEvent;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

public final class BlockEntityCapabilityBindings {
    private final Map<BlockEntityType<?>, List<Binding<?, ?>>> bindings = new HashMap<>();

    public <B extends BlockEntity, T> void register(BlockEntityType<B> type, ResourceLocation id,
            Capability<T> capability, BiFunction<B, Direction, T> lookup) {
        bindings.computeIfAbsent(type, ignored -> new ArrayList<>()).add(new Binding<>(id, capability, lookup));
    }

    public void attach(AttachCapabilitiesEvent<BlockEntity> event) {
        List<Binding<?, ?>> matching = bindings.get(event.getObject().getType());
        if (matching != null) {
            for (Binding<?, ?> binding : matching) {
                binding.attach(event);
            }
        }
    }

    private record Binding<B extends BlockEntity, T>(ResourceLocation id, Capability<T> capability,
            BiFunction<B, Direction, T> lookup) {
        @SuppressWarnings("unchecked")
        void attach(AttachCapabilitiesEvent<BlockEntity> event) {
            // Bindings are keyed by the BlockEntityType that produced this entity.
            B owner = (B) event.getObject();
            Map<Direction, LazyOptional<T>> values = new HashMap<>();
            event.addCapability(id, new ICapabilityProvider() {
                @Override
                public <R> @NotNull LazyOptional<R> getCapability(@NotNull Capability<R> requested,
                        @Nullable Direction side) {
                    if (requested != capability) {
                        return LazyOptional.empty();
                    }
                    LazyOptional<T> existing = values.get(side);
                    if (existing == null) {
                        T value = lookup.apply(owner, side);
                        if (value == null) {
                            return LazyOptional.empty();
                        }
                        existing = LazyOptional.of(() -> value);
                        values.put(side, existing);
                    }
                    return existing.cast();
                }
            });
            event.addListener(() -> {
                values.values().forEach(LazyOptional::invalidate);
                values.clear();
            });
        }
    }
}
