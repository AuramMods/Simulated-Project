package dev.eriksonn.aeronautics.neoforge;

import dev.eriksonn.aeronautics.neoforge.index.AeroParticleTypesNeoForge;
import com.tterrag.registrate.util.OneTimeEventReceiver;
import dev.eriksonn.aeronautics.Aeronautics;
import dev.eriksonn.aeronautics.AeronauticsClient;
import dev.eriksonn.aeronautics.events.AeronauticsClientEvents;
import dev.eriksonn.aeronautics.index.AeroBlocks;
import dev.eriksonn.aeronautics.index.client.AeroRenderTypes;
import dev.eriksonn.aeronautics.neoforge.events.AeroNeoForgeClientEvents;
import foundry.veil.platform.VeilEventPlatform;
import net.createmod.catnip.config.ui.BaseConfigScreen;
import net.minecraft.client.renderer.ItemBlockRenderTypes;
import net.minecraft.client.renderer.RenderType;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModContainer;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;
import net.minecraftforge.event.TickEvent.ClientTickEvent;
import net.minecraftforge.client.ConfigScreenHandler.ConfigScreenFactory;
import net.minecraftforge.common.MinecraftForge;

import java.util.Set;
import java.util.stream.Collectors;

public class AeronauticsNeoForgeClient {
	static void init(final IEventBus modBus, final ModContainer container) {
		modBus.addListener(AeroParticleTypesNeoForge::registerParticleProviders);
		MinecraftForge.EVENT_BUS.register(AeroNeoForgeClientEvents.class);
		modBus.register(AeroNeoForgeClientEvents.ModBusEvents.class);
		container.registerExtensionPoint(ConfigScreenFactory.class, () -> new ConfigScreenFactory((mc, parent) -> new BaseConfigScreen(parent, Aeronautics.MOD_ID)));

		VeilEventPlatform.INSTANCE.onVeilRegisterBlockLayers(event -> {
			event.registerBlockLayer(AeroRenderTypes.levitite());
			event.registerBlockLayer(AeroRenderTypes.levititeGhosts());
		});

		AeronauticsClient.init();
	}
}
