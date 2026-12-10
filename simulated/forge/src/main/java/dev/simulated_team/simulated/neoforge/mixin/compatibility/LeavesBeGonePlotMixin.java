package dev.simulated_team.simulated.neoforge.mixin.compatibility;

import dev.ryanhcode.sable.sublevel.plot.PlotChunkHolder;
import dev.ryanhcode.sable.sublevel.plot.ServerLevelPlot;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.ticks.LevelChunkTicks;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.lang.reflect.Field;

@Mixin(value = ServerLevelPlot.class, remap = false)
abstract class LeavesBeGonePlotMixin {
    @Unique
    private static Field simulated$leafTicks;

    @Inject(method = "addChunkHolder", at = @At("HEAD"))
    private void simulated$initializeLeafTicks(final ChunkPos pos, final PlotChunkHolder holder,
                                               final boolean light, final CallbackInfo callback) {
        if (!ModList.get().isLoaded("leavesbegone")) {
            return;
        }

        // Sable builds plot chunks through the LevelChunk constructor that Leaves Be Gone skips.
        final LevelChunk chunk = holder.getChunk();
        if (simulated$leafTicks == null) {
            simulated$leafTicks = ObfuscationReflectionHelper.findField(LevelChunk.class, "leavesbegone$randomBlockTicks");
        }
        try {
            if (simulated$leafTicks.get(chunk) == null) {
                simulated$leafTicks.set(chunk, new LevelChunkTicks<>());
            }
        } catch (final IllegalAccessException exception) {
            throw new IllegalStateException("Unable to initialize Leaves Be Gone ticks for Sable plot chunk " + pos, exception);
        }
    }
}
