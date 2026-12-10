package dev.simulated_team.simulated.network.packets.linked_typewriter;

import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.blocks.redstone.linked_typewriter.LinkedTypewriterBlockEntity;
import dev.simulated_team.simulated.index.SimStats;
import dev.simulated_team.simulated.network.ServerPacketContext;
import io.netty.buffer.ByteBuf;
import net.minecraft.core.BlockPos;
import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import org.lwjgl.glfw.GLFW;

public record TypewriterKeyInteractionPacket(BlockPos interactionPos, int key, int scanCode, int action /*If it's being pressed etc*/) implements SimPacket {
    public static final Type<TypewriterKeyInteractionPacket> TYPE = new Type<>(Simulated.path("key_interaction"), TypewriterKeyInteractionPacket.class);

    public static final PacketCodec<ByteBuf, TypewriterKeyInteractionPacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.BLOCK_POS, TypewriterKeyInteractionPacket::interactionPos,
            PacketBufferCodecs.INT, TypewriterKeyInteractionPacket::key,
            PacketBufferCodecs.INT, TypewriterKeyInteractionPacket::scanCode,
            PacketBufferCodecs.INT, TypewriterKeyInteractionPacket::action,
            TypewriterKeyInteractionPacket::new);

    public void handle(final ServerPacketContext context) {
        final Level level = context.level();

        if (!level.isLoaded(this.interactionPos)) {
            return;
        }

        final BlockEntity be = level.getBlockEntity(this.interactionPos);

        if (be instanceof final LinkedTypewriterBlockEntity typeWriter) {
            final boolean pressed = this.action == GLFW.GLFW_PRESS;
            if (pressed) {
                SimStats.TYPEWRITER_KEY_PRESSES.awardTo(context.player());
            }
            typeWriter.onKeyInteraction(context.player().getUUID(), null, this.key, pressed);
        }
    }

    @Override
    public Type<? extends SimPacket> type() {
        return TYPE;
    }
}
