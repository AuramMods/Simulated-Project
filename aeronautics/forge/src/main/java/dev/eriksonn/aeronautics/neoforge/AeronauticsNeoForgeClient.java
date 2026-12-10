package dev.eriksonn.aeronautics.neoforge;

import dev.eriksonn.aeronautics.Aeronautics;
import dev.eriksonn.aeronautics.AeronauticsClient;
import dev.eriksonn.aeronautics.neoforge.events.AeroNeoForgeClientEvents;
import dev.eriksonn.aeronautics.neoforge.index.AeroParticleTypesNeoForge;
import net.createmod.catnip.config.ui.BaseConfigScreen;
import net.minecraftforge.client.ConfigScreenHandler.ConfigScreenFactory;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModContainer;

public class AeronauticsNeoForgeClient {
	static void init(final IEventBus modBus, final ModContainer container) {
		modBus.addListener(AeroParticleTypesNeoForge::registerParticleProviders);
		MinecraftForge.EVENT_BUS.register(AeroNeoForgeClientEvents.class);
		modBus.register(AeroNeoForgeClientEvents.ModBusEvents.class);
		container.registerExtensionPoint(ConfigScreenFactory.class, () -> new ConfigScreenFactory((mc, parent) -> new BaseConfigScreen(parent, Aeronautics.MOD_ID)));

		AeronauticsClient.init();
	}
}
