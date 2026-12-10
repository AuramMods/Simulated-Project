package dev.simulated_team.simulated.neoforge.service.compat;

import dan200.computercraft.api.network.wired.WiredElement;
import dan200.computercraft.api.peripheral.IPeripheral;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.neoforge.service.BlockEntityCapabilityBindings;
import dev.simulated_team.simulated.service.compat.SimPeripheralService;
import java.util.function.Supplier;
import java.util.ArrayList;
import java.util.List;
import net.minecraftforge.common.MinecraftForge;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.common.capabilities.CapabilityManager;
import net.minecraftforge.common.capabilities.CapabilityToken;
import net.minecraftforge.event.AttachCapabilitiesEvent;

public class NeoForgeSimPeripheralService implements SimPeripheralService {
    private static final Capability<IPeripheral> PERIPHERAL = CapabilityManager.get(new CapabilityToken<>() {});
    private static final Capability<WiredElement> WIRED_ELEMENT = CapabilityManager.get(new CapabilityToken<>() {});
    private static final BlockEntityCapabilityBindings BINDINGS = new BlockEntityCapabilityBindings();

    private static final List<Runnable> PENDING = new ArrayList<>();

    public static void registerAttachments() {
        PENDING.forEach(Runnable::run);
        PENDING.clear();
        MinecraftForge.EVENT_BUS.addGenericListener(BlockEntity.class, NeoForgeSimPeripheralService::attachCapabilities);
    }

    private static void attachCapabilities(AttachCapabilitiesEvent<BlockEntity> event) {
        BINDINGS.attach(event);
    }

    @Override
    public <T extends BlockEntity> void addPeripheral(Supplier<BlockEntityType<T>> type,
            CapabilityGetter<T, IPeripheral> getter) {
        PENDING.add(() -> BINDINGS.register(type.get(), Simulated.path("peripheral"), PERIPHERAL, getter::get));
    }

    @Override
    public <T extends BlockEntity> void addWired(Supplier<BlockEntityType<T>> type,
            CapabilityGetter<T, WiredElement> getter) {
        PENDING.add(() -> BINDINGS.register(type.get(), Simulated.path("wired_element"), WIRED_ELEMENT, getter::get));
    }
}
