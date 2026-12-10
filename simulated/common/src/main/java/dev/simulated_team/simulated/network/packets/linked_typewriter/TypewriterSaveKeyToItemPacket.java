package dev.simulated_team.simulated.network.packets.linked_typewriter;

import com.mojang.serialization.DataResult;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.blocks.redstone.linked_typewriter.LinkedTypewriterEntries;
import dev.simulated_team.simulated.index.SimBlocks;
import dev.simulated_team.simulated.index.SimBlockEntityTypes;
import dev.simulated_team.simulated.network.ServerPacketContext;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtOps;
import net.minecraft.nbt.Tag;
import net.minecraft.network.FriendlyByteBuf;
import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;

public record TypewriterSaveKeyToItemPacket(InteractionHand hand, LinkedTypewriterEntries.KeyboardEntry entry) implements SimPacket {

    public static Type<TypewriterSaveKeyToItemPacket> TYPE = new Type<>(Simulated.path("linked_typewriter_bind_item"), TypewriterSaveKeyToItemPacket.class);

    public static PacketCodec<FriendlyByteBuf, TypewriterSaveKeyToItemPacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.INT, (packet) -> packet.hand.ordinal(),
            LinkedTypewriterEntries.KeyboardEntry.STREAM_CODEC, TypewriterSaveKeyToItemPacket::entry,
            (h, e) -> new TypewriterSaveKeyToItemPacket(InteractionHand.values()[h], e));

    public void handle(final ServerPacketContext context) {
        final ServerPlayer player = context.player();
        final ItemStack item = player.getItemInHand(this.hand);

        if (!item.is(SimBlocks.LINKED_TYPEWRITER.asItem())) {
            return;
        }
        final CompoundTag storedTag = BlockItem.getBlockEntityData(item);
        final CompoundTag currentTag = storedTag == null ? new CompoundTag() : storedTag.copy();

        final DataResult<Tag> result = LinkedTypewriterEntries.KeyboardEntry.CODEC.encodeStart(NbtOps.INSTANCE, this.entry);
        if (result.error().isPresent()) {
            Simulated.LOGGER.warn("Unable to process entry for item saving!: {}", result.error().get().message());
            return;
        }

        final CompoundTag entryTag = (CompoundTag) result.getOrThrow(false, ignored -> {});
        if (!currentTag.contains("Keys")) {
            currentTag.put("Keys", new ListTag());
        }

        final ListTag keys = currentTag.getList("Keys", Tag.TAG_COMPOUND);
        boolean alreadyPresent = false;

        for (int i = 0; i < keys.size(); i++) {
            final Tag key = keys.get(i);
            final int glfwKey = ((CompoundTag) key).getInt("GLFWKey");

            if (glfwKey == this.entry.glfwKeyCode) {
                alreadyPresent = true;
                keys.set(i, entryTag);
                break;
            }
        }

        if (!alreadyPresent) {
            keys.add(entryTag);
        }

        currentTag.put("Keys", keys);
        BlockItem.setBlockEntityData(item, SimBlockEntityTypes.LINKED_TYPEWRITER.get(), currentTag);
    }

    @Override
    public Type<? extends SimPacket> type() {
        return TYPE;
    }
}
