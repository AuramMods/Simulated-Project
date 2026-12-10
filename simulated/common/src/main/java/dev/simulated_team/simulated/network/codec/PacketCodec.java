package dev.simulated_team.simulated.network.codec;

import java.util.function.BiConsumer;
import java.util.function.BiFunction;
import java.util.function.Function;

public interface PacketCodec<B, T> {
    T decode(B buffer);

    void encode(B buffer, T value);

    static <B, T> PacketCodec<B, T> of(BiConsumer<B, T> encoder, Function<B, T> decoder) {
        return new PacketCodec<>() {
            @Override
            public T decode(B buffer) {
                return decoder.apply(buffer);
            }

            @Override
            public void encode(B buffer, T value) {
                encoder.accept(buffer, value);
            }
        };
    }

    static <B, T> PacketCodec<B, T> unit(T value) {
        return of((buffer, ignored) -> {}, buffer -> value);
    }

    default <R> PacketCodec<B, R> apply(Function<PacketCodec<B, T>, PacketCodec<B, R>> transform) {
        return transform.apply(this);
    }

    default <R> PacketCodec<B, R> map(Function<T, R> decode, Function<R, T> encode) {
        return of((buffer, value) -> encode(buffer, encode.apply(value)),
                buffer -> decode.apply(decode(buffer)));
    }

    static <B, T, A> PacketCodec<B, T> composite(
            PacketCodec<? super B, A> codec1, Function<T, A> field1,
            Function<A, T> constructor) {
        return of((buffer, value) -> {
            codec1.encode(buffer, field1.apply(value));
        }, buffer -> constructor.apply(codec1.decode(buffer)));
    }

    static <B, T, A, C> PacketCodec<B, T> composite(
            PacketCodec<? super B, A> codec1, Function<T, A> field1,
            PacketCodec<? super B, C> codec2, Function<T, C> field2,
            BiFunction<A, C, T> constructor) {
        return of((buffer, value) -> {
            codec1.encode(buffer, field1.apply(value));
            codec2.encode(buffer, field2.apply(value));
        }, buffer -> constructor.apply(codec1.decode(buffer), codec2.decode(buffer)));
    }

    static <B, T, A, C, D> PacketCodec<B, T> composite(
            PacketCodec<? super B, A> codec1, Function<T, A> field1,
            PacketCodec<? super B, C> codec2, Function<T, C> field2,
            PacketCodec<? super B, D> codec3, Function<T, D> field3,
            Function3<A, C, D, T> constructor) {
        return of((buffer, value) -> {
            codec1.encode(buffer, field1.apply(value));
            codec2.encode(buffer, field2.apply(value));
            codec3.encode(buffer, field3.apply(value));
        }, buffer -> constructor.apply(codec1.decode(buffer), codec2.decode(buffer), codec3.decode(buffer)));
    }

    static <B, T, A, C, D, E> PacketCodec<B, T> composite(
            PacketCodec<? super B, A> codec1, Function<T, A> field1,
            PacketCodec<? super B, C> codec2, Function<T, C> field2,
            PacketCodec<? super B, D> codec3, Function<T, D> field3,
            PacketCodec<? super B, E> codec4, Function<T, E> field4,
            Function4<A, C, D, E, T> constructor) {
        return of((buffer, value) -> {
            codec1.encode(buffer, field1.apply(value));
            codec2.encode(buffer, field2.apply(value));
            codec3.encode(buffer, field3.apply(value));
            codec4.encode(buffer, field4.apply(value));
        }, buffer -> constructor.apply(codec1.decode(buffer), codec2.decode(buffer), codec3.decode(buffer), codec4.decode(buffer)));
    }

    static <B, T, A, C, D, E, F> PacketCodec<B, T> composite(
            PacketCodec<? super B, A> codec1, Function<T, A> field1,
            PacketCodec<? super B, C> codec2, Function<T, C> field2,
            PacketCodec<? super B, D> codec3, Function<T, D> field3,
            PacketCodec<? super B, E> codec4, Function<T, E> field4,
            PacketCodec<? super B, F> codec5, Function<T, F> field5,
            Function5<A, C, D, E, F, T> constructor) {
        return of((buffer, value) -> {
            codec1.encode(buffer, field1.apply(value));
            codec2.encode(buffer, field2.apply(value));
            codec3.encode(buffer, field3.apply(value));
            codec4.encode(buffer, field4.apply(value));
            codec5.encode(buffer, field5.apply(value));
        }, buffer -> constructor.apply(codec1.decode(buffer), codec2.decode(buffer), codec3.decode(buffer), codec4.decode(buffer), codec5.decode(buffer)));
    }

    static <B, T, A, C, D, E, F, G> PacketCodec<B, T> composite(
            PacketCodec<? super B, A> codec1, Function<T, A> field1,
            PacketCodec<? super B, C> codec2, Function<T, C> field2,
            PacketCodec<? super B, D> codec3, Function<T, D> field3,
            PacketCodec<? super B, E> codec4, Function<T, E> field4,
            PacketCodec<? super B, F> codec5, Function<T, F> field5,
            PacketCodec<? super B, G> codec6, Function<T, G> field6,
            Function6<A, C, D, E, F, G, T> constructor) {
        return of((buffer, value) -> {
            codec1.encode(buffer, field1.apply(value));
            codec2.encode(buffer, field2.apply(value));
            codec3.encode(buffer, field3.apply(value));
            codec4.encode(buffer, field4.apply(value));
            codec5.encode(buffer, field5.apply(value));
            codec6.encode(buffer, field6.apply(value));
        }, buffer -> constructor.apply(codec1.decode(buffer), codec2.decode(buffer), codec3.decode(buffer), codec4.decode(buffer), codec5.decode(buffer), codec6.decode(buffer)));
    }

    @FunctionalInterface
    interface Function3<A, C, D, T> {
        T apply(A value1, C value2, D value3);
    }

    @FunctionalInterface
    interface Function4<A, C, D, E, T> {
        T apply(A value1, C value2, D value3, E value4);
    }

    @FunctionalInterface
    interface Function5<A, C, D, E, F, T> {
        T apply(A value1, C value2, D value3, E value4, F value5);
    }

    @FunctionalInterface
    interface Function6<A, C, D, E, F, G, T> {
        T apply(A value1, C value2, D value3, E value4, F value5, G value6);
    }
}
