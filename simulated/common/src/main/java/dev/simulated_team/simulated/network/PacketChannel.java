package dev.simulated_team.simulated.network;

import dev.simulated_team.simulated.network.codec.PacketCodec;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.BiConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkEvent;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.PacketDistributor;
import net.minecraftforge.network.simple.SimpleChannel;

public final class PacketChannel {
    private static final Map<String, PacketChannel> CHANNELS = new ConcurrentHashMap<>();
    private final SimpleChannel channel;
    private int nextDiscriminator;

    private PacketChannel(String namespace, String protocolVersion) {
        ResourceLocation id = ResourceLocation.fromNamespaceAndPath(namespace, "network");
        channel = NetworkRegistry.newSimpleChannel(id, () -> protocolVersion,
                protocolVersion::equals, protocolVersion::equals);
    }

    public static PacketChannel create(String namespace, String protocolVersion) {
        return CHANNELS.compute(namespace, (key, existing) -> {
            if (existing != null) {
                throw new IllegalStateException("Duplicate packet channel for " + key);
            }
            return new PacketChannel(key, protocolVersion);
        });
    }

    public <T extends SimPacket> void registerServerbound(SimPacket.Type<T> type,
            PacketCodec<? super FriendlyByteBuf, T> codec, BiConsumer<T, ServerPacketContext> handler) {
        register(type, codec, NetworkDirection.PLAY_TO_SERVER, (packet, context) -> {
            ServerPlayer sender = context.getSender();
            if (sender != null) {
                handler.accept(packet, new ServerPacketContext(sender));
            }
        });
    }

    public <T extends SimPacket> void registerClientbound(SimPacket.Type<T> type,
            PacketCodec<? super FriendlyByteBuf, T> codec, BiConsumer<T, ClientPacketContext> handler) {
        register(type, codec, NetworkDirection.PLAY_TO_CLIENT, (packet, context) ->
                DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> ClientDispatch.handle(packet, handler)));
    }

    private <T extends SimPacket> void register(SimPacket.Type<T> type, PacketCodec<? super FriendlyByteBuf, T> codec,
            NetworkDirection direction, BiConsumer<T, NetworkEvent.Context> handler) {
        channel.messageBuilder(type.packetClass(), nextDiscriminator++, direction)
                .encoder((packet, buffer) -> codec.encode(buffer, packet))
                .decoder(codec::decode)
                .consumerMainThread((packet, context) -> handler.accept(packet, context.get()))
                .add();
    }

    public static PacketSink server() {
        return to(PacketDistributor.SERVER.noArg());
    }

    public static PacketSink player(ServerPlayer player) {
        return to(PacketDistributor.PLAYER.with(() -> player));
    }

    public static PacketSink tracking(Entity entity) {
        return to(PacketDistributor.TRACKING_ENTITY.with(() -> entity));
    }

    public static PacketSink tracking(BlockEntity blockEntity) {
        return packets -> {
            if (blockEntity.getLevel() instanceof ServerLevel level) {
                tracking(level, blockEntity.getBlockPos()).sendPacket(packets);
            }
        };
    }

    public static PacketSink tracking(ServerLevel level, BlockPos pos) {
        return packets -> {
            LevelChunk chunk = level.getChunkSource().getChunkNow(pos.getX() >> 4, pos.getZ() >> 4);
            if (chunk != null) {
                to(PacketDistributor.TRACKING_CHUNK.with(() -> chunk)).sendPacket(packets);
            }
        };
    }

    public static PacketSink all(MinecraftServer server) {
        return packets -> {
            for (ServerPlayer player : server.getPlayerList().getPlayers()) {
                player(player).sendPacket(packets);
            }
        };
    }

    private static PacketSink to(PacketDistributor.PacketTarget target) {
        return packets -> {
            for (SimPacket packet : packets) {
                CHANNELS.get(packet.type().id().getNamespace()).channel.send(target, packet);
            }
        };
    }

    private static final class ClientDispatch {
        static <T extends SimPacket> void handle(final T packet, final BiConsumer<T, ClientPacketContext> handler) {
            final net.minecraft.client.Minecraft client = net.minecraft.client.Minecraft.getInstance();
            if (client.player != null && client.level != null) {
                handler.accept(packet, new ClientPacketContext(client.player, client.level));
            }
        }
    }

    @FunctionalInterface
    public interface PacketSink {
        void sendPacket(SimPacket... packets);
    }
}
