package dev.simulated_team.simulated.data.advancements;

import net.minecraft.advancements.CriteriaTriggers;
import net.minecraft.resources.ResourceLocation;

import java.util.LinkedList;
import java.util.List;

public class SimAdvancementTriggers {
    private static final List<SimpleSimulatedTrigger> TRIGGERS = new LinkedList<>();

    public static SimpleSimulatedTrigger addSimple(final String modid, final String id) {
        final SimpleSimulatedTrigger instance = new SimpleSimulatedTrigger(new ResourceLocation(modid, id));
        TRIGGERS.add(instance);
        return instance;
    }

    public static void register() {
        TRIGGERS.forEach(CriteriaTriggers::register);
    }

}