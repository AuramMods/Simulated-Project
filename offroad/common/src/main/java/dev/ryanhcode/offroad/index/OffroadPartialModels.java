package dev.ryanhcode.offroad.index;

import dev.engine_room.flywheel.lib.model.baked.PartialModel;
import dev.ryanhcode.offroad.Offroad;
import dev.ryanhcode.offroad.content.components.TireLike;
import java.util.List;

public class OffroadPartialModels {

	public static final PartialModel
			DIODE_LEFT = block("wheel_mount/diode_left"),
			DIODE_RIGHT = block("wheel_mount/diode_right"),
			TELE_OUTER = block("wheel_mount/tele_outer"),
			TELE_INNER = block("wheel_mount/tele_inner"),
			TELE_MOUNT = block("wheel_mount/mount"),
			SPRING_UPPER = block("wheel_mount/spring_upper"),
			SPRING_MIDDLE = block("wheel_mount/spring_middle"),
			SPRING_LOWER = block("wheel_mount/spring_lower"),
			ROCK_CUTTING_WHEEL_WHEEL = block("rockcutting_wheel/wheel");

	// Flywheel holds weak references until the model reload registers these locations.
	private static final List<PartialModel> TIRE_MODELS = List.of(
			TireLike.SMALL_TIRE, TireLike.TIRE, TireLike.LARGE_TIRE, TireLike.MONSTROUS_TIRE)
			.stream().flatMap(tire -> tire.model().stream()).map(PartialModel::of).toList();

	private static PartialModel block(final String path) {
		return PartialModel.of(Offroad.path("block/" + path));
	}

	public static void init() {
	}
}
