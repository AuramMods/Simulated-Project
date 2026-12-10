package dev.eriksonn.aeronautics.neoforge.content.fluids;

import com.mojang.blaze3d.shaders.FogShape;
import com.mojang.blaze3d.systems.RenderSystem;
import com.tterrag.registrate.builders.FluidBuilder;
import net.createmod.catnip.theme.Color;
import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.client.extensions.common.IClientFluidTypeExtensions;
import net.minecraftforge.fluids.FluidType;
import org.joml.Vector3f;

import java.util.function.Consumer;
import java.util.function.Supplier;

public abstract class AeroFluidType extends FluidType {

	private Vector3f fogColor;
	private Supplier<Float> fogDistance;
	private final ResourceLocation stillTexture;
	private final ResourceLocation flowingTexture;

	public AeroFluidType(Properties properties, ResourceLocation stillTexture, ResourceLocation flowingTexture) {
		super(properties);
		this.stillTexture = stillTexture;
		this.flowingTexture = flowingTexture;
	}

	public static FluidBuilder.FluidTypeFactory create(int fogColor, Supplier<Float> fogDistance, Factory factory) {
		return (p, s, f) -> {
			AeroFluidType fluidType = factory.create(p, s, f);
			fluidType.fogColor = new Color(fogColor, false).asVectorF();
			fluidType.fogDistance = fogDistance;
			return fluidType;
		};
	}

	public interface Factory {
		AeroFluidType create(Properties properties, ResourceLocation stillTexture, ResourceLocation flowingTexture);
	}

	@Override
	public void initializeClient(final Consumer<IClientFluidTypeExtensions> consumer) {
		consumer.accept(new IClientFluidTypeExtensions() {
			@Override
			public ResourceLocation getStillTexture() {
				return AeroFluidType.this.stillTexture;
			}

			@Override
			public ResourceLocation getFlowingTexture() {
				return AeroFluidType.this.flowingTexture;
			}

			@Override
			public Vector3f modifyFogColor(Camera camera, float partialTick, ClientLevel level, int renderDistance,
										   float darkenWorldAmount, Vector3f fluidFogColor) {
				return AeroFluidType.this.fogColor == null ? fluidFogColor : AeroFluidType.this.fogColor;
			}

			@Override
			public void modifyFogRender(Camera camera, FogRenderer.FogMode mode, float renderDistance, float partialTick,
										float nearDistance, float farDistance, FogShape shape) {
				float modifier = AeroFluidType.this.fogDistance.get();
				if (modifier != 1.0f) {
					RenderSystem.setShaderFogShape(FogShape.CYLINDER);
					RenderSystem.setShaderFogStart(-8);
					RenderSystem.setShaderFogEnd(96.0f * modifier);
				}
			}
		});
	}
}
