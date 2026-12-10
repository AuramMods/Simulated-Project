package dev.simulated_team.simulated.registrate.neoforge;

import com.tterrag.registrate.AbstractRegistrate;
import com.tterrag.registrate.builders.BlockEntityBuilder;
import com.tterrag.registrate.builders.BuilderCallback;
import dev.simulated_team.simulated.registrate.SimBlockEntityBuilder;
import net.minecraft.world.level.block.entity.BlockEntity;

@SuppressWarnings("unchecked")
public class SimBlockEntityBuilderImpl<T extends BlockEntity, P> extends SimBlockEntityBuilder<T, P> {
    protected SimBlockEntityBuilderImpl(final AbstractRegistrate<?> owner, final P parent, final String name, final BuilderCallback callback, final BlockEntityFactory<T> factory) {
        super(owner, parent, name, callback, factory);
    }

    public static <T extends BlockEntity, P> BlockEntityBuilder<T, P> create(final AbstractRegistrate<?> owner, final P parent, final String name, final BuilderCallback callback, final BlockEntityBuilder.BlockEntityFactory<T> factory) {
        return new SimBlockEntityBuilderImpl(owner, parent, name, callback, factory);
    }

}
