package dev.eriksonn.aeronautics.content.particle;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import dev.simulated_team.simulated.content.particle.ForgeParticleOptions;
import dev.eriksonn.aeronautics.index.AeroParticleTypes;
import net.minecraft.client.particle.ParticleEngine;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.network.FriendlyByteBuf;
import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.network.codec.PacketCodec;

public class HotAirEmberParticleData implements ForgeParticleOptions<HotAirEmberParticleData> {

    private static final MapCodec<HotAirEmberParticleData> CODEC = RecordCodecBuilder.mapCodec((i) -> i.group(
                    Codec.BOOL.fieldOf("isSoul").forGetter((p) -> p.isSoul)
    ).apply(i, HotAirEmberParticleData::new));

    private static final PacketCodec<FriendlyByteBuf, HotAirEmberParticleData> STREAM_CODEC = PacketCodec.composite(
            PacketBufferCodecs.BOOL, (p) -> p.isSoul,
            HotAirEmberParticleData::new);

    protected final boolean isSoul;

    public HotAirEmberParticleData(final boolean isSoul) {
        this.isSoul = isSoul;
    }

    public HotAirEmberParticleData() {
        this.isSoul = false;
    }

    @Override
    public ParticleType<?> getType() {
        return AeroParticleTypes.HOT_AIR_EMBER.get();
    }

    @Override
    public ParticleEngine.SpriteParticleRegistration<HotAirEmberParticleData> getMetaFactory() {
        return HotAirEmberParticle.Factory::new;
    }

    @Override
    public Codec<HotAirEmberParticleData> getCodec(final ParticleType<HotAirEmberParticleData> particleType) {
        return CODEC.codec();
    }

    @Override
    public PacketCodec<? super FriendlyByteBuf, HotAirEmberParticleData> getStreamCodec() {
        return STREAM_CODEC;
    }
    @Override
    public HotAirEmberParticleData options() {
        return this;
    }
}
