package dev.eriksonn.aeronautics.gametest;

import dev.eriksonn.aeronautics.content.blocks.hot_air.hot_air_burner.HotAirBurnerBlock;
import dev.eriksonn.aeronautics.index.AeroBlocks;
import dev.simulated_team.simulated.Simulated;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.BlockItem;
import net.minecraftforge.gametest.GameTestHolder;

@GameTestHolder(Simulated.MOD_ID)
public class HotAirTest {
    @GameTest
    public static void burner(GameTestHelper helper) {
        BlockItem item = (BlockItem) AeroBlocks.HOT_AIR_BURNER.asItem();
        var state = item.getBlock().defaultBlockState();
        BlockPos pos = helper.absolutePos(BlockPos.ZERO);
        helper.assertTrue(state.getLightEmission(helper.getLevel(), pos) == 0, "Held burner must be dark");
        helper.assertTrue(state.setValue(HotAirBurnerBlock.POWERED, true).getLightEmission(helper.getLevel(), pos) == 15,
                "Powered burner must emit full light");
        helper.succeed();
    }
}
