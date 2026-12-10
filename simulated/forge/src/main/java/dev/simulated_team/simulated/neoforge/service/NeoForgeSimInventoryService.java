package dev.simulated_team.simulated.neoforge.service;

import com.simibubi.create.content.contraptions.MountedStorageManager;
import com.tterrag.registrate.util.nullness.NonNullConsumer;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.multiloader.energy.SingleBattery;
import dev.simulated_team.simulated.multiloader.energy.SingleBatteryWrapper;
import dev.simulated_team.simulated.multiloader.inventory.AbstractContainer;
import dev.simulated_team.simulated.multiloader.inventory.InventoryLoaderWrapper;
import dev.simulated_team.simulated.multiloader.inventory.neoforge.ContainerWrapper;
import dev.simulated_team.simulated.multiloader.inventory.neoforge.InventoryLoaderWrapperImpl;
import dev.simulated_team.simulated.multiloader.tanks.SingleTank;
import dev.simulated_team.simulated.multiloader.tanks.neoforge.SingleTankWrapper;
import dev.simulated_team.simulated.service.SimInventoryService;
import java.util.function.BiFunction;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.event.AttachCapabilitiesEvent;
import net.minecraftforge.items.IItemHandler;
import org.jetbrains.annotations.Nullable;

public class NeoForgeSimInventoryService implements SimInventoryService {
    private static final BlockEntityCapabilityBindings BINDINGS = new BlockEntityCapabilityBindings();

    public static void attachCapabilities(AttachCapabilitiesEvent<BlockEntity> event) {
        BINDINGS.attach(event);
    }

    @Override
    public <T extends BlockEntity> NonNullConsumer<BlockEntityType<T>> registerInventory(
            BiFunction<T, Direction, AbstractContainer> getter) {
        return type -> BINDINGS.register(type, Simulated.path("inventory"), ForgeCapabilities.ITEM_HANDLER, (be, dir) -> {
            AbstractContainer container = getter.apply(be, dir);
            return container == null ? null : new ContainerWrapper<>(container);
        });
    }

    @Override
    public <T extends BlockEntity> NonNullConsumer<BlockEntityType<T>> registerTank(
            BiFunction<T, Direction, SingleTank> getter) {
        return type -> BINDINGS.register(type, Simulated.path("tank"), ForgeCapabilities.FLUID_HANDLER, (be, dir) -> {
            SingleTank tank = getter.apply(be, dir);
            return tank == null ? null : new SingleTankWrapper(tank);
        });
    }

    @Override
    public <T extends BlockEntity> NonNullConsumer<BlockEntityType<T>> registerBattery(
            BiFunction<T, Direction, SingleBattery> getter) {
        return type -> BINDINGS.register(type, Simulated.path("battery"), ForgeCapabilities.ENERGY, (be, dir) -> {
            SingleBattery battery = getter.apply(be, dir);
            return battery == null ? null : new SingleBatteryWrapper(battery);
        });
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends InventoryLoaderWrapper> T getInventory(@Nullable BlockEntity be, @Nullable Direction dir) {
        IItemHandler handler = be == null ? null : be.getCapability(ForgeCapabilities.ITEM_HANDLER, dir).orElse(null);
        return handler == null ? null : (T) new InventoryLoaderWrapperImpl(handler);
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends InventoryLoaderWrapper> T getWrappedAllItemsFromContraption(MountedStorageManager manager) {
        return (T) new InventoryLoaderWrapperImpl(manager.getAllItems());
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends InventoryLoaderWrapper> T getWrappedMountedItemsFromContraption(MountedStorageManager manager) {
        return (T) new InventoryLoaderWrapperImpl(manager.getMountedItems());
    }
}
