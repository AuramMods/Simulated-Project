package dev.simulated_team.simulated.neoforge.service;

import com.simibubi.create.AllTags;
import dev.simulated_team.simulated.service.SimItemService;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraftforge.common.ForgeHooks;

public class NeoForgeSimItemService implements SimItemService {
    @Override
    public int getBurnTime(ItemStack stack) {
        return ForgeHooks.getBurnTime(stack, RecipeType.SMELTING);
    }

    @Override
    public int getSuperheatedBurnTime(ItemStack stack) {
        // Use Create 6.0.8's special-fuel tag and burn time.
        return AllTags.AllItemTags.BLAZE_BURNER_FUEL_SPECIAL.matches(stack) ? 3200 : 0;
    }
}
