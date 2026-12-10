package dev.simulated_team.simulated.content.particle;

import com.mojang.brigadier.StringReader;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.exceptions.DynamicCommandExceptionType;
import com.simibubi.create.foundation.particle.ICustomParticleDataWithSprite;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.nbt.TagParser;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.chat.Component;

public interface ForgeParticleOptions<T extends ParticleOptions> extends ParticleOptions, ICustomParticleDataWithSprite<T> {
    DynamicCommandExceptionType INVALID_OPTIONS = new DynamicCommandExceptionType(
            error -> Component.literal("Invalid particle options: " + error));

    T options();

    PacketCodec<? super FriendlyByteBuf, T> getStreamCodec();

    @Override
    default void writeToNetwork(final FriendlyByteBuf buffer) {
        this.getStreamCodec().encode(buffer, this.options());
    }

    @Override
    default Deserializer<T> getDeserializer() {
        return new Deserializer<>() {
            @Override
            public T fromCommand(final ParticleType<T> type, final StringReader reader) throws CommandSyntaxException {
                final CompoundTag options;
                if (reader.canRead(2) && reader.peek() == ' ' && reader.peek(1) == '{') {
                    reader.skip();
                    options = new TagParser(reader).readStruct();
                } else {
                    options = new CompoundTag();
                }
                final var result = getCodec(type).parse(NbtOps.INSTANCE, options);
                if (result.error().isPresent()) {
                    throw INVALID_OPTIONS.createWithContext(reader, result.error().get().message());
                }
                return result.result().orElseThrow();
            }

            @Override
            public T fromNetwork(final ParticleType<T> type, final FriendlyByteBuf buffer) {
                return getStreamCodec().decode(buffer);
            }
        };
    }

    @Override
    default String writeToString() {
        return BuiltInRegistries.PARTICLE_TYPE.getKey(this.getType()) + " " + this.writeOptions();
    }

    private String writeOptions() {
        @SuppressWarnings("unchecked")
        final ParticleType<T> type = (ParticleType<T>) this.getType();
        return this.getCodec(type).encodeStart(NbtOps.INSTANCE, this.options())
                .getOrThrow(false, ignored -> {}).toString();
    }
}
