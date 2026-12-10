package dev.simulated_team.simulated.util;

import com.mojang.serialization.Codec;
import java.util.function.Function;
import java.util.function.Supplier;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import org.jetbrains.annotations.Nullable;

/** A typed key for a mod value in an item's Forge 1.20.1 NBT. */
public final class StackDataKey<T> {
    private final String key;
    private final Supplier<Codec<T>> codec;
    private final Function<ItemStack, T> defaultValue;

    public StackDataKey(ResourceLocation id, Codec<T> codec) {
        this(id, () -> codec, stack -> null);
    }

    public StackDataKey(ResourceLocation id, Supplier<Codec<T>> codec, Function<ItemStack, T> defaultValue) {
        this.key = id.toString();
        this.codec = codec;
        this.defaultValue = defaultValue;
    }

    public @Nullable T get(ItemStack stack) {
        CompoundTag data = stack.getTag();
        Tag value = data == null ? null : data.get(key);
        return value == null ? defaultValue.apply(stack)
                : codec.get().parse(NbtOps.INSTANCE, value).result().orElseGet(() -> defaultValue.apply(stack));
    }

    public boolean has(ItemStack stack) {
        return get(stack) != null;
    }

    public void set(ItemStack stack, T value) {
        set(stack.getOrCreateTag(), value);
    }

    public void set(CompoundTag data, T value) {
        Tag encoded = codec.get().encodeStart(NbtOps.INSTANCE, value).getOrThrow(false, message -> {});
        data.put(key, encoded);
    }

    public void remove(ItemStack stack) {
        stack.removeTagKey(key);
    }
}
