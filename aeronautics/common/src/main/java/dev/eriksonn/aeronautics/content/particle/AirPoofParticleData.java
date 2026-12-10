package dev.eriksonn.aeronautics.content.particle;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.Codec;
import dev.simulated_team.simulated.content.particle.ForgeParticleOptions;
import dev.eriksonn.aeronautics.index.AeroParticleTypes;
import net.minecraft.client.particle.ParticleEngine;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.network.FriendlyByteBuf;
import dev.simulated_team.simulated.network.codec.PacketCodec;

public class AirPoofParticleData implements ForgeParticleOptions<AirPoofParticleData> {
    public static final AirPoofParticleData INSTANCE = new AirPoofParticleData();
    private static final MapCodec<AirPoofParticleData> CODEC = MapCodec.unit(INSTANCE);
    private static final PacketCodec<FriendlyByteBuf, AirPoofParticleData> STREAM_CODEC = PacketCodec.unit(INSTANCE);

    private AirPoofParticleData() {}

    @Override
    public ParticleEngine.SpriteParticleRegistration<AirPoofParticleData> getMetaFactory() {
        return AirPoofParticle.Factory::new;
    }

    @Override
    public Codec<AirPoofParticleData> getCodec(final ParticleType<AirPoofParticleData> type) {
        return CODEC.codec();
    }

    @Override
    public PacketCodec<? super FriendlyByteBuf, AirPoofParticleData> getStreamCodec() {
        return STREAM_CODEC;
    }

    @Override
    public ParticleType<?> getType() {
        return AeroParticleTypes.AIR_POOF.get();
    }
    @Override
    public AirPoofParticleData options() {
        return this;
    }
}
