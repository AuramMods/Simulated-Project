package dev.simulated_team.simulated.gametest;

import com.simibubi.create.content.kinetics.base.KineticBlockEntity;
import dev.simulated_team.simulated.util.extra_kinetics.ExtraKinetics;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestAssertPosException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.entity.BlockEntity;

import java.util.function.ToDoubleFunction;

public final class SimulatedGameTestHelper {
    private static final double SPEED_TOLERANCE = 1e-6;

    private SimulatedGameTestHelper() {}

    public static <T extends BlockEntity> T getBlockEntity(final GameTestHelper helper, final BlockPos pos,
                                                           final Class<T> type) {
        final BlockEntity blockEntity = helper.getBlockEntity(pos);
        if (!type.isInstance(blockEntity)) {
            throw failure(helper, pos, "Expected " + type.getSimpleName() + ", got " + blockEntity);
        }
        return type.cast(blockEntity);
    }

    public static <T extends KineticBlockEntity> void assertKineticsSpeed(final GameTestHelper helper, final BlockPos pos,
                                                                        final Class<T> type, final ToDoubleFunction<T> expected) {
        final T blockEntity = getBlockEntity(helper, pos, type);
        assertSpeed(helper, pos, blockEntity.getSpeed(), expected.applyAsDouble(blockEntity));
    }

    public static void assertKineticsSpeed(final GameTestHelper helper, final BlockPos pos, final double expected) {
        assertKineticsSpeed(helper, pos, KineticBlockEntity.class, be -> expected);
    }

    public static <T extends KineticBlockEntity> void assertExtraKineticsSpeed(final GameTestHelper helper, final BlockPos pos,
                                                                             final Class<T> type, final double speed,
                                                                             final ToDoubleFunction<T> extraSpeed) {
        final T blockEntity = getBlockEntity(helper, pos, type);
        if (!(blockEntity instanceof final ExtraKinetics extra) || extra.getExtraKinetics() == null) {
            throw failure(helper, pos, "Expected extra kinetics");
        }
        assertSpeed(helper, pos, blockEntity.getSpeed(), speed);
        assertSpeed(helper, pos, extra.getExtraKinetics().getSpeed(), extraSpeed.applyAsDouble(blockEntity));
    }

    public static void assertExtraKineticsSpeed(final GameTestHelper helper, final BlockPos pos,
                                                final double speed, final double extraSpeed) {
        assertExtraKineticsSpeed(helper, pos, KineticBlockEntity.class, speed, be -> extraSpeed);
    }

    private static void assertSpeed(final GameTestHelper helper, final BlockPos pos, final double actual, final double expected) {
        if (Math.abs(Math.abs(actual) - Math.abs(expected)) >= SPEED_TOLERANCE) {
            throw failure(helper, pos, "Expected %.2f speed, got %.2f".formatted(Math.abs(expected), Math.abs(actual)));
        }
    }

    private static GameTestAssertPosException failure(final GameTestHelper helper, final BlockPos pos, final String message) {
        return new GameTestAssertPosException(message, helper.absolutePos(pos), pos, helper.getTick());
    }
}
