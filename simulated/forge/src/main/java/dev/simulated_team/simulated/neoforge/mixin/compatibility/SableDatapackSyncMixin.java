package dev.simulated_team.simulated.neoforge.mixin.compatibility;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import dev.ryanhcode.sable.forge.SableForgeBootstrap;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.TickTask;
import net.minecraftforge.event.OnDatapackSyncEvent;
import org.spongepowered.asm.mixin.Mixin;

@Mixin(value = SableForgeBootstrap.class, remap = false)
abstract class SableDatapackSyncMixin {
    @WrapMethod(method = "syncDataPack")
    private void simulated$syncAfterVanillaTags(OnDatapackSyncEvent event, Operation<Void> original) {
        MinecraftServer server = event.getPlayerList().getServer();
        // Forge fires the event before sending the tags Sable uses to resolve physics selectors.
        server.tell(new TickTask(server.getTickCount(), () -> original.call(event)));
    }
}
