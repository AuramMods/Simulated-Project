package dev.simulated_team.simulated.neoforge.service;

import dev.simulated_team.simulated.service.SimFluidService;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.material.Fluid;
import net.minecraftforge.fluids.FluidStack;
import net.minecraftforge.fluids.FluidUtil;

public class NeoForgeSimFluidService implements SimFluidService {
    @Override
    public long mbToLoaderUnits(long mb) {
        return mb;
    }

    @Override
    public Fluid getFluidInItem(ItemStack stack) {
        return FluidUtil.getFluidContained(stack).map(FluidStack::getFluid).orElse(null);
    }
}
