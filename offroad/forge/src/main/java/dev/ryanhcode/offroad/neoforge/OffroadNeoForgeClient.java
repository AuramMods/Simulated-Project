package dev.ryanhcode.offroad.neoforge;

import dev.ryanhcode.offroad.Offroad;
import dev.ryanhcode.offroad.OffroadClient;
import net.createmod.catnip.config.ui.BaseConfigScreen;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModContainer;
import net.minecraftforge.client.ConfigScreenHandler.ConfigScreenFactory;

public class OffroadNeoForgeClient {
	static void init(final IEventBus modBus, final ModContainer container) {
		container.registerExtensionPoint(ConfigScreenFactory.class, () -> new ConfigScreenFactory((mc, parent) -> new BaseConfigScreen(parent, Offroad.MOD_ID)));

		OffroadClient.init();
	}

}
