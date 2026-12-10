package dev.simulated_team.simulated.multiloader.tanks;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.Fluids;
import org.jetbrains.annotations.Nullable;

/** The fluid and NBT in a tank, independent of its volume. */
public record CFluidType(Fluid fluid, @Nullable CompoundTag data) {
    public static final CFluidType BLANK = new CFluidType(Fluids.EMPTY, null);

    public CFluidType {
        data = data == null || data.isEmpty() ? null : data.copy();
    }

    @Override
    public @Nullable CompoundTag data() {
        return data == null ? null : data.copy();
    }

    public boolean isBlank() {
        return this.equals(BLANK);
    }

    public CompoundTag write() {
        CompoundTag tag = new CompoundTag();
        tag.putString("Fluid", BuiltInRegistries.FLUID.getKey(this.fluid).toString());
        if (this.data != null) {
            tag.put("data", this.data.copy());
        }
        return tag;
    }

    public static CFluidType read(CompoundTag tag) {
        ResourceLocation id = ResourceLocation.tryParse(tag.getString("Fluid"));
        Fluid fluid = id == null ? Fluids.EMPTY : BuiltInRegistries.FLUID.get(id);
        CompoundTag data = tag.contains("data", Tag.TAG_COMPOUND) ? tag.getCompound("data") : null;
        return new CFluidType(fluid, data);
    }

    @Override
    public boolean equals(Object obj) {
        return obj instanceof CFluidType other
                && this.fluid.isSame(other.fluid)
                && java.util.Objects.equals(this.data, other.data);
    }

    @Override
    public int hashCode() {
        // A source fluid and its flowing form can compare equal.
        return java.util.Objects.hashCode(this.data);
    }
}
