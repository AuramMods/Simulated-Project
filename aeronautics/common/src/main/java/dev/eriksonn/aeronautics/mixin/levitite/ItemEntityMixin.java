package dev.eriksonn.aeronautics.mixin.levitite;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import dev.eriksonn.aeronautics.content.components.Levitating;
import dev.eriksonn.aeronautics.index.AeroDataComponents;
import net.createmod.catnip.math.VecHelper;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

@Mixin(ItemEntity.class)
public abstract class ItemEntityMixin extends Entity {
    public ItemEntityMixin(final EntityType<?> entityType, final Level level) {
        super(entityType, level);
    }

    @Shadow public abstract ItemStack getItem();

    @ModifyExpressionValue(method = "tick", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/entity/item/ItemEntity;isNoGravity()Z"))
    private boolean aeronautics$levitatingGravity(final boolean noGravity) {
        return noGravity || AeroDataComponents.LEVITATING.has(this.getItem());
    }

    @ModifyArg(method = "tick", index = 1, at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/entity/item/ItemEntity;move(Lnet/minecraft/world/entity/MoverType;Lnet/minecraft/world/phys/Vec3;)V"))
    private Vec3 aeronautics$levitatingDragAndSparkles(final Vec3 movement) {
        final Levitating component = AeroDataComponents.LEVITATING.get(this.getItem());
        if (component != null) {
            final float dragFraction = Mth.clamp(component.dragFraction(), 0, 1);
            final Vec3 slowed = movement.scale(dragFraction);
            this.setDeltaMovement(slowed);

            if (this.level().isClientSide && component.particle().isPresent()) {
                if (this.level().random.nextFloat() < Mth.clamp(this.getItem().getCount() - 10, 5, 100) / 64f) {
                    final Vec3 ppos = VecHelper.offsetRandomly(this.getPosition(0), this.level().random, 0.4f).add(0, 0.3, 0);
                    this.level().addParticle(component.particle().get(), ppos.x, ppos.y, ppos.z, 0, 0, 0);
                }
            }
            return slowed;
        }
        return movement;
    }
}
