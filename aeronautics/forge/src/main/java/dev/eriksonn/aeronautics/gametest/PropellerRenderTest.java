package dev.eriksonn.aeronautics.gametest;

import com.simibubi.create.content.kinetics.base.KineticBlockEntity;
import dev.eriksonn.aeronautics.content.blocks.propeller.bearing.propeller_bearing.PropellerBearingBlockEntity;
import dev.eriksonn.aeronautics.index.AeroBlockEntityTypes;
import dev.eriksonn.aeronautics.index.AeroBlocks;
import dev.eriksonn.aeronautics.index.AeroEntityTypes;
import dev.simulated_team.simulated.Simulated;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.util.Mth;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder(Simulated.MOD_ID)
public class PropellerRenderTest {
    @GameTest(template = "hotairtest.burner")
    @PrefixGameTestTemplate(false)
    public static void bearingFrameAngle(GameTestHelper helper) {
        PropellerBearingBlockEntity bearing = AeroBlockEntityTypes.PROPELLER_BEARING.create(
                BlockPos.ZERO, AeroBlocks.PROPELLER_BEARING.getDefaultState());
        var serverRotor = AeroEntityTypes.PROPELLER_CONTROLLED_CONTRAPTION.create(helper.getLevel());
        var viewerRotor = AeroEntityTypes.PROPELLER_CONTROLLED_CONTRAPTION.create(helper.getLevel());
        for (float rpm : new float[]{256, 15, 60, -60, 0}) {
            serverRotor.setShaftRpm(rpm);
            viewerRotor.getEntityData().assignValues(serverRotor.getEntityData().packDirty());
            helper.assertTrue(viewerRotor.getShaftRpm() == rpm, "Tracked rotor lost shaft RPM");

            float delta = KineticBlockEntity.convertToAngular(rpm);
            bearing.prevAngle = rpm < 0 ? 1 : 359;
            bearing.setAngle((bearing.prevAngle + delta) % 360);
            for (float frame : new float[]{0, .25f, .5f, 1}) {
                float expected = bearing.prevAngle + frame * delta;
                float error = Mth.wrapDegrees(bearing.getRenderAngle(frame) - expected);
                helper.assertTrue(Math.abs(error) < .001f, "Incorrect frame angle at " + rpm + " RPM");
            }
        }
        helper.succeed();
    }
}
