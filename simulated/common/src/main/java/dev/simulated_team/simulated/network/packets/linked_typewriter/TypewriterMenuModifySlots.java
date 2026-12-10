package dev.simulated_team.simulated.network.packets.linked_typewriter;

import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.blocks.redstone.linked_typewriter.screen.LinkedTypewriterMenuCommon;
import dev.simulated_team.simulated.network.ServerPacketContext;
import net.minecraft.network.FriendlyByteBuf;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;

public record TypewriterMenuModifySlots(ItemStack first, ItemStack second) implements SimPacket {

    public static Type<TypewriterMenuModifySlots> TYPE = new Type<>(Simulated.path("entry_modify"), TypewriterMenuModifySlots.class);

    public static PacketCodec<FriendlyByteBuf, TypewriterMenuModifySlots> CODEC = PacketCodec.composite(
            PacketBufferCodecs.ITEM_STACK, TypewriterMenuModifySlots::first,
            PacketBufferCodecs.ITEM_STACK, TypewriterMenuModifySlots::second,
            TypewriterMenuModifySlots::new
    );

    public void handle(final ServerPacketContext context) {
        final ServerPlayer player = context.player();

        if (player.containerMenu instanceof final LinkedTypewriterMenuCommon menu) {
            menu.ghostInventory.setStackInSlot(0, this.first);
            menu.ghostInventory.setStackInSlot(1, this.second);
        }
    }

    @Override
    public Type<? extends SimPacket> type() {
        return TYPE;
    }
}
