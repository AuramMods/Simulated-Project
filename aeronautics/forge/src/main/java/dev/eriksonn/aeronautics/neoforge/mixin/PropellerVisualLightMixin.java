package dev.eriksonn.aeronautics.neoforge.mixin;

import com.simibubi.create.content.contraptions.AbstractContraptionEntity;
import com.simibubi.create.content.contraptions.render.ContraptionVisual;
import dev.engine_room.flywheel.api.visualization.VisualEmbedding;
import dev.engine_room.flywheel.api.visualization.VisualizationContext;
import dev.engine_room.flywheel.lib.visual.AbstractEntityVisual;
import dev.eriksonn.aeronautics.content.blocks.propeller.bearing.contraption.PropellerBearingContraptionEntity;
import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.companion.math.BoundingBox3d;
import dev.ryanhcode.sable.neoforge.compatibility.flywheel.SableFlywheelLightStorage;
import dev.ryanhcode.sable.neoforge.mixinterface.compatibility.flywheel.EmbeddedEnvironmentExtension;
import dev.ryanhcode.sable.sublevel.ClientSubLevel;
import net.minecraft.world.phys.AABB;
import org.joml.Matrix4f;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

@Mixin(value = ContraptionVisual.class, remap = false)
abstract class PropellerVisualLightMixin extends AbstractEntityVisual<AbstractContraptionEntity> {
    @Shadow @Final protected VisualEmbedding embedding;
    @Unique private final Matrix4f aeronautics$identity = new Matrix4f();

    protected PropellerVisualLightMixin(VisualizationContext context, AbstractContraptionEntity entity, float partialTick) {
        super(context, entity, partialTick);
    }

    @ModifyVariable(method = "checkAndUpdateLightSections", at = @At("STORE"), ordinal = 0)
    private AABB aeronautics$collectWorldLight(AABB bounds) {
        if (entity instanceof PropellerBearingContraptionEntity) {
            ClientSubLevel body = Sable.HELPER.getContainingClient(entity);
            if (body != null) {
                // The static scene samples the composed world transform. Track those same sections.
                if (embedding instanceof EmbeddedEnvironmentExtension environment) {
                    environment.sable$setLightingInfo(aeronautics$identity, SableFlywheelLightStorage.STATIC_SCENE_ID, 1);
                }
                return new BoundingBox3d(bounds).transform(body.renderPose()).toMojang();
            }
        }
        return bounds;
    }
}
