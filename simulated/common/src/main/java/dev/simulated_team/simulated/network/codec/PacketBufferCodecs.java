package dev.simulated_team.simulated.network.codec;

import com.mojang.datafixers.util.Pair;
import com.mojang.serialization.Codec;
import io.netty.buffer.ByteBuf;
import io.netty.handler.codec.DecoderException;
import io.netty.handler.codec.EncoderException;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.function.Function;
import java.util.function.IntFunction;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.nbt.NbtOps;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;

public final class PacketBufferCodecs {
    private static final int MAX_COLLECTION_SIZE = 65536;

    public static final PacketCodec<ByteBuf, Boolean> BOOL = PacketCodec.of(ByteBuf::writeBoolean, ByteBuf::readBoolean);
    public static final PacketCodec<ByteBuf, Integer> INT = PacketCodec.of(ByteBuf::writeInt, ByteBuf::readInt);
    public static final PacketCodec<ByteBuf, Float> FLOAT = PacketCodec.of(ByteBuf::writeFloat, ByteBuf::readFloat);
    public static final PacketCodec<ByteBuf, Double> DOUBLE = PacketCodec.of(ByteBuf::writeDouble, ByteBuf::readDouble);
    public static final PacketCodec<ByteBuf, String> STRING_UTF8 =
            PacketCodec.of((b, v) -> friendly(b).writeUtf(v), b -> friendly(b).readUtf());
    public static final PacketCodec<ByteBuf, UUID> UUID =
            PacketCodec.of((b, v) -> friendly(b).writeUUID(v), b -> friendly(b).readUUID());
    public static final PacketCodec<ByteBuf, BlockPos> BLOCK_POS =
            PacketCodec.of((b, v) -> friendly(b).writeBlockPos(v), b -> friendly(b).readBlockPos());
    public static final PacketCodec<ByteBuf, ResourceLocation> RESOURCE_LOCATION =
            PacketCodec.of((b, v) -> friendly(b).writeResourceLocation(v), b -> friendly(b).readResourceLocation());
    public static final PacketCodec<FriendlyByteBuf, ItemStack> ITEM_STACK =
            PacketCodec.of(FriendlyByteBuf::writeItem, FriendlyByteBuf::readItem);
    public static final PacketCodec<ByteBuf, Direction> DIRECTION = ofEnum(Direction.class);
    public static final PacketCodec<ByteBuf, InteractionHand> HAND = ofEnum(InteractionHand.class);
    public static final PacketCodec<ByteBuf, Vec3> VEC3 = PacketCodec.composite(
            DOUBLE, Vec3::x, DOUBLE, Vec3::y, DOUBLE, Vec3::z, Vec3::new);
    public static final PacketCodec<ByteBuf, Quaternionf> QUATERNIONF = PacketCodec.composite(
            FLOAT, Quaternionf::x, FLOAT, Quaternionf::y, FLOAT, Quaternionf::z, FLOAT, Quaternionf::w,
            Quaternionf::new);

    private PacketBufferCodecs() {}

    public static <T extends Enum<T>> PacketCodec<ByteBuf, T> ofEnum(Class<T> type) {
        T[] values = type.getEnumConstants();
        return PacketCodec.of((buffer, value) -> friendly(buffer).writeVarInt(value.ordinal()), buffer -> {
            int index = friendly(buffer).readVarInt();
            if (index < 0 || index >= values.length) {
                throw new DecoderException("Invalid " + type.getSimpleName() + " ordinal " + index);
            }
            return values[index];
        });
    }

    public static <T> PacketCodec<ByteBuf, ResourceKey<T>> resourceKey(ResourceKey<? extends Registry<T>> registry) {
        return RESOURCE_LOCATION.map(id -> ResourceKey.create(registry, id), ResourceKey::location);
    }

    public static <B, F, S> PacketCodec<B, Pair<F, S>> pair(PacketCodec<? super B, F> first,
            PacketCodec<? super B, S> second) {
        return PacketCodec.composite(first, Pair::getFirst, second, Pair::getSecond, Pair::of);
    }

    public static <T> PacketCodec<ByteBuf, T> fromCodec(Codec<T> codec) {
        return PacketCodec.of((b, v) -> friendly(b).writeWithCodec(NbtOps.INSTANCE, codec, v),
                b -> friendly(b).readWithCodec(NbtOps.INSTANCE, codec));
    }

    public static <B extends ByteBuf, T> PacketCodec<B, Optional<T>> optional(PacketCodec<? super B, T> codec) {
        return PacketCodec.of((buffer, value) -> {
            buffer.writeBoolean(value.isPresent());
            value.ifPresent(element -> codec.encode(buffer, element));
        }, buffer -> buffer.readBoolean() ? Optional.of(codec.decode(buffer)) : Optional.empty());
    }

    public static <B extends ByteBuf, T> Function<PacketCodec<B, T>, PacketCodec<B, List<T>>> list() {
        return list(MAX_COLLECTION_SIZE);
    }

    public static <B extends ByteBuf, T> Function<PacketCodec<B, T>, PacketCodec<B, List<T>>> list(int maximum) {
        return codec -> collection(ArrayList::new, codec, maximum);
    }

    public static <B extends ByteBuf, T, C extends Collection<T>> PacketCodec<B, C> collection(
            IntFunction<C> factory, PacketCodec<? super B, T> codec) {
        return collection(factory, codec, MAX_COLLECTION_SIZE);
    }

    private static <B extends ByteBuf, T, C extends Collection<T>> PacketCodec<B, C> collection(
            IntFunction<C> factory, PacketCodec<? super B, T> codec, int maximum) {
        return PacketCodec.of((buffer, values) -> {
            writeSize(buffer, values.size(), maximum);
            for (T value : values) {
                codec.encode(buffer, value);
            }
        }, buffer -> {
            int size = readSize(buffer, maximum);
            C values = factory.apply(size);
            for (int i = 0; i < size; i++) {
                values.add(codec.decode(buffer));
            }
            return values;
        });
    }

    public static <B extends ByteBuf, K, V, M extends Map<K, V>> PacketCodec<B, M> map(
            IntFunction<M> factory, PacketCodec<? super B, K> key, PacketCodec<? super B, V> value) {
        return PacketCodec.of((buffer, values) -> {
            writeSize(buffer, values.size(), MAX_COLLECTION_SIZE);
            values.forEach((k, v) -> {
                key.encode(buffer, k);
                value.encode(buffer, v);
            });
        }, buffer -> {
            int size = readSize(buffer, MAX_COLLECTION_SIZE);
            M values = factory.apply(size);
            for (int i = 0; i < size; i++) {
                values.put(key.decode(buffer), value.decode(buffer));
            }
            return values;
        });
    }

    public static FriendlyByteBuf friendly(ByteBuf buffer) {
        return buffer instanceof FriendlyByteBuf friendly ? friendly : new FriendlyByteBuf(buffer);
    }

    private static void writeSize(ByteBuf buffer, int size, int maximum) {
        if (size > maximum) {
            throw new EncoderException("Collection has " + size + " entries, maximum is " + maximum);
        }
        friendly(buffer).writeVarInt(size);
    }

    private static int readSize(ByteBuf buffer, int maximum) {
        int size = friendly(buffer).readVarInt();
        if (size < 0 || size > maximum) {
            throw new DecoderException("Collection has " + size + " entries, maximum is " + maximum);
        }
        return size;
    }
}
