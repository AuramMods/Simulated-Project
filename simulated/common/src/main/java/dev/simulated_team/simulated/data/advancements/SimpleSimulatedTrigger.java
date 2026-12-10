package dev.simulated_team.simulated.data.advancements;

import com.google.gson.JsonObject;
import net.minecraft.advancements.critereon.AbstractCriterionTriggerInstance;
import net.minecraft.advancements.critereon.ContextAwarePredicate;
import net.minecraft.advancements.critereon.DeserializationContext;
import net.minecraft.advancements.critereon.SimpleCriterionTrigger;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;

public class SimpleSimulatedTrigger extends SimpleCriterionTrigger<SimpleSimulatedTrigger.Instance> {
    private final ResourceLocation id;

    public SimpleSimulatedTrigger(final ResourceLocation id) {
        this.id = id;
    }

    @Override
    public ResourceLocation getId() {
        return this.id;
    }

    public void trigger(final ServerPlayer player) {
        super.trigger(player, instance -> true);
    }

    public Instance instance() {
        return new Instance(this.id, ContextAwarePredicate.ANY);
    }

    @Override
    protected Instance createInstance(final JsonObject json, final ContextAwarePredicate player,
                                      final DeserializationContext context) {
        return new Instance(this.id, player);
    }

    public static class Instance extends AbstractCriterionTriggerInstance {
        private Instance(final ResourceLocation id, final ContextAwarePredicate player) {
            super(id, player);
        }
    }
}
