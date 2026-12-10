package dev.simulated_team.simulated.multiloader.inventory;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import org.jetbrains.annotations.Nullable;

/** The item and NBT in an inventory slot, independent of its count. */
public record ItemInfoWrapper(Item type, @Nullable CompoundTag tag) {
    public ItemInfoWrapper {
        tag = tag == null ? null : tag.copy();
    }

    @Override
    public @Nullable CompoundTag tag() {
        return tag == null ? null : tag.copy();
    }

    public static ItemInfoWrapper generateFromStack(ItemStack stack) {
        return new ItemInfoWrapper(stack.getItem(), stack.getTag());
    }

    public static ItemStack generateFromInfo(ItemInfoWrapper info) {
        ItemStack stack = new ItemStack(info.type());
        stack.setTag(info.tag());
        return stack;
    }
}
