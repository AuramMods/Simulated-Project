package dev.eriksonn.aeronautics.content.blocks.hot_air.hot_air_burner;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import com.simibubi.create.foundation.blockEntity.renderer.SmartBlockEntityRenderer;
import dev.engine_room.flywheel.lib.util.ShadersModHelper;
import dev.eriksonn.aeronautics.index.AeroPartialModels;
import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.sublevel.ClientSubLevel;
import dev.simulated_team.simulated.util.SimColors;
import net.createmod.catnip.render.CachedBuffers;
import net.createmod.catnip.render.SuperByteBuffer;
import net.createmod.ponder.api.level.PonderLevel;
import net.irisshaders.iris.api.v0.IrisApi;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.phys.Vec3;

public class HotAirBurnerRenderer extends SmartBlockEntityRenderer<HotAirBurnerBlockEntity> {
    private static final ResourceLocation FIRE = ResourceLocation.parse("minecraft:block/fire_0");
    private static final ResourceLocation SOUL_FIRE = ResourceLocation.parse("minecraft:block/soul_fire_0");

    public HotAirBurnerRenderer(final BlockEntityRendererProvider.Context context) {
        super(context);
    }

    @Override
    protected void renderSafe(final HotAirBurnerBlockEntity be, final float partialTicks, final PoseStack ms, final MultiBufferSource buffer, final int light, final int overlay) {
        final float signalStrength = Math.max(0, be.getSignalStrength() / 15F);
        final SuperByteBuffer indicator = CachedBuffers.partial(AeroPartialModels.HOT_AIR_BURNER_INDICATOR, be.getBlockState());
        final VertexConsumer vb = buffer.getBuffer(RenderType.cutoutMipped());
        indicator.light(light)
                .color(SimColors.redstone(signalStrength))
                .renderInto(ms, vb);

        if (signalStrength > 0.0 && !(ShadersModHelper.isShaderPackInUse() && IrisApi.getInstance().isRenderingShadowPass())) {
            renderFlame(be, partialTicks, ms, buffer);
        }
        super.renderSafe(be, partialTicks, ms, buffer, light, overlay);
    }

    private static void renderFlame(final HotAirBurnerBlockEntity be, final float partialTicks, final PoseStack ms,
                                    final MultiBufferSource buffer) {
        final Vec3 center = be.getBlockPos().getCenter();
        final Minecraft minecraft = Minecraft.getInstance();
        Vec3 camera = minecraft.gameRenderer.getMainCamera().getPosition();

        if (be.getLevel() instanceof PonderLevel) {
            camera = minecraft.getCameraEntity().getPosition(partialTicks);
        }

        if (Sable.HELPER.getContaining(be) instanceof final ClientSubLevel sublevel) {
            camera = sublevel.renderPose(partialTicks).transformPositionInverse(camera);
        }

        final HotAirBurnerBlock.Variant variant = be.getBlockState().getValue(HotAirBurnerBlock.VARIANT);
        final ResourceLocation texture = variant == HotAirBurnerBlock.Variant.FIRE ? FIRE : SOUL_FIRE;
        final TextureAtlasSprite flame = minecraft.getTextureAtlas(InventoryMenu.BLOCK_ATLAS).apply(texture);
        final float intensity = Mth.clamp(be.getFlameIntensity(partialTicks), 0.0f, 1.0f);
        final float halfWidth = Mth.lerp(intensity, 0.32f, 0.54f);
        final float height = Mth.lerp(intensity, 0.65f, 1.65f);
        final float angle = (float) Math.atan2(camera.x() - center.x(), camera.z() - center.z());

        // Use the block-entity buffer so Oculus routes the flame to the active shader pack's attachments.
        final VertexConsumer vertices = buffer.getBuffer(Sheets.cutoutBlockSheet());
        ms.pushPose();
        ms.translate(0.5, 0.44, 0.5);
        ms.mulPose(Axis.YP.rotation(angle));
        final PoseStack.Pose pose = ms.last();
        flameVertex(vertices, pose, -halfWidth, 0.0f, flame.getU0(), flame.getV1());
        flameVertex(vertices, pose, halfWidth, 0.0f, flame.getU1(), flame.getV1());
        flameVertex(vertices, pose, halfWidth, height, flame.getU1(), flame.getV0());
        flameVertex(vertices, pose, -halfWidth, height, flame.getU0(), flame.getV0());
        ms.popPose();
    }

    private static void flameVertex(final VertexConsumer vertices, final PoseStack.Pose pose, final float x, final float y,
                                    final float u, final float v) {
        vertices.vertex(pose.pose(), x, y, 0.0f).color(255, 255, 255, 255).uv(u, v)
                .overlayCoords(OverlayTexture.NO_OVERLAY).uv2(LightTexture.FULL_BRIGHT)
                .normal(pose.normal(), 0.0f, 0.0f, 1.0f).endVertex();
    }
}
