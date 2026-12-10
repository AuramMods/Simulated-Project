package dev.eriksonn.aeronautics.content.particle;

import com.mojang.serialization.Codec;
import dev.eriksonn.aeronautics.index.AeroParticleTypes;
import dev.simulated_team.simulated.content.particle.ForgeParticleOptions;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import net.minecraft.client.particle.LargeSmokeParticle;
import net.minecraft.client.particle.ParticleEngine;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.FriendlyByteBuf;

public final class BurnerSmokeParticleData implements ForgeParticleOptions<BurnerSmokeParticleData> {
    public static final BurnerSmokeParticleData INSTANCE = new BurnerSmokeParticleData();

    private BurnerSmokeParticleData() {}

    @Override
    public ParticleEngine.SpriteParticleRegistration<BurnerSmokeParticleData> getMetaFactory() {
        return sprites -> {
            // Fancy Block Particles replaces the vanilla smoke IDs with floating block meshes.
            final LargeSmokeParticle.Provider provider = new LargeSmokeParticle.Provider(sprites);
            return (data, level, x, y, z, vx, vy, vz) ->
                    provider.createParticle(ParticleTypes.LARGE_SMOKE, level, x, y, z, vx, vy, vz);
        };
    }

    @Override
    public Codec<BurnerSmokeParticleData> getCodec(final ParticleType<BurnerSmokeParticleData> type) {
        return Codec.unit(INSTANCE);
    }

    @Override
    public PacketCodec<? super FriendlyByteBuf, BurnerSmokeParticleData> getStreamCodec() {
        return PacketCodec.unit(INSTANCE);
    }

    @Override
    public ParticleType<?> getType() {
        return AeroParticleTypes.BURNER_SMOKE.get();
    }

    @Override
    public BurnerSmokeParticleData options() {
        return this;
    }
}
