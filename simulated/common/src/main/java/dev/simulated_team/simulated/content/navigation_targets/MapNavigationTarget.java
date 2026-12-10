package dev.simulated_team.simulated.content.navigation_targets;

import dev.simulated_team.simulated.content.blocks.nav_table.NavTableBlockEntity;
import dev.simulated_team.simulated.content.blocks.nav_table.navigation_target.NavigationTarget;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.level.saveddata.maps.MapBanner;
import net.minecraft.world.level.saveddata.maps.MapDecoration;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;

public class MapNavigationTarget implements NavigationTarget {
    // These are the exploration markers available in Minecraft 1.20.1.
    private static final EnumSet<MapDecoration.Type> TARGETS = EnumSet.of(
            MapDecoration.Type.MANSION, MapDecoration.Type.MONUMENT, MapDecoration.Type.RED_X);

    @Override
    public @Nullable Vec3 getTarget(final NavTableBlockEntity navBE, final ItemStack stack) {
        if (MapItem.getMapId(stack) == null) {
            return null;
        }

        final Vec3 pos = navBE.getProjectedSelfPos();
        double closestDistance = Double.POSITIVE_INFINITY;
        Vec3 closest = null;

        final CompoundTag stackTag = stack.getTag();
        if (stackTag != null) {
            for (final Tag tag : stackTag.getList("Decorations", Tag.TAG_COMPOUND)) {
                final CompoundTag marker = (CompoundTag) tag;
                if (!TARGETS.contains(MapDecoration.Type.byIcon(marker.getByte("type")))) {
                    continue;
                }
                final double x = marker.getDouble("x");
                final double z = marker.getDouble("z");
                final double distance = pos.distanceToSqr(x, pos.y, z);
                if (distance < closestDistance) {
                    closest = new Vec3(x, pos.y, z);
                    closestDistance = distance;
                }
            }
        }

        final MapItemSavedData map = MapItem.getSavedData(stack, navBE.getLevel());
        if (map != null) {
            for (final MapBanner banner : map.getBanners()) {
                final Vec3 bannerPos = Vec3.atCenterOf(banner.getPos());
                final double distance = pos.distanceToSqr(bannerPos.x, pos.y, bannerPos.z);
                if (distance < closestDistance) {
                    closest = bannerPos;
                    closestDistance = distance;
                }
            }
        }
        return closest;
    }
}
