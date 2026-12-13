package dev.eriksonn.aeronautics.neoforge.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.simibubi.create.content.contraptions.AbstractContraptionEntity;
import com.simibubi.create.content.contraptions.render.ContraptionMatrices;
import dev.eriksonn.aeronautics.content.blocks.propeller.bearing.contraption.PropellerBearingContraptionEntity;
import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.companion.math.Pose3dc;
import dev.ryanhcode.sable.sublevel.ClientSubLevel;
import net.createmod.catnip.animation.AnimationTickHolder;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = ContraptionMatrices.class, remap = false)
abstract class PropellerRenderLightMixin {
    @Shadow @Final private Matrix4f world;
    @Shadow @Final private Matrix4f light;
    @Shadow @Final private PoseStack model;

    @Inject(method = "setup", at = @At("RETURN"))
    private void aeronautics$useWorldLight(PoseStack stack, AbstractContraptionEntity entity, CallbackInfo ci) {
        if (!(entity instanceof PropellerBearingContraptionEntity)) return;
        ClientSubLevel body = Sable.HELPER.getContainingClient(entity);
        if (body == null) return;

        float partialTick = AnimationTickHolder.getPartialTicks();
        Pose3dc pose = body.renderPose(partialTick);
        Vec3 anchor = pose.transformPosition(entity.getPosition(partialTick));
        world.translation((float) anchor.x, (float) anchor.y, (float) anchor.z).rotate(new Quaternionf(pose.orientation()));
        light.set(world).mul(model.last().pose());
    }
}
