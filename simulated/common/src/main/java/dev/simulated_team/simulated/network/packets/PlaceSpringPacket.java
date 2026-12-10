package dev.simulated_team.simulated.network.packets;

import net.minecraft.util.Mth;
import dev.ryanhcode.sable.Sable;
import dev.ryanhcode.sable.sublevel.SubLevel;
import dev.simulated_team.simulated.Simulated;
import dev.simulated_team.simulated.content.blocks.spring.SpringBlock;
import dev.simulated_team.simulated.content.blocks.spring.SpringBlockEntity;
import dev.simulated_team.simulated.content.items.spring.SpringItem;
import dev.simulated_team.simulated.content.items.spring.SpringItemHandler;
import dev.simulated_team.simulated.index.SimBlocks;
import dev.simulated_team.simulated.network.ServerPacketContext;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.FriendlyByteBuf;
import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import dev.simulated_team.simulated.network.codec.PacketCodec;
import dev.simulated_team.simulated.network.SimPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.stats.Stats;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

public record PlaceSpringPacket(BlockPos parentPos, BlockPos childPos, Direction parentFacing, Direction childFacing,
                                InteractionHand hand) implements SimPacket {

    public static Type<PlaceSpringPacket> TYPE = new Type<>(Simulated.path("place_spring"), PlaceSpringPacket.class);

    public static PacketCodec<FriendlyByteBuf, PlaceSpringPacket> CODEC = PacketCodec.composite(
            PacketBufferCodecs.INT, (packet) -> packet.hand().ordinal(),
            PacketBufferCodecs.BLOCK_POS, PlaceSpringPacket::parentPos,
            PacketBufferCodecs.BLOCK_POS, PlaceSpringPacket::childPos,
            PacketBufferCodecs.DIRECTION, PlaceSpringPacket::parentFacing,
            PacketBufferCodecs.DIRECTION, PlaceSpringPacket::childFacing,
            (hand, parentPos, childPos, parentFacing, childFacing) -> new PlaceSpringPacket(parentPos, childPos, parentFacing, childFacing, hand == 0 ? InteractionHand.MAIN_HAND : InteractionHand.OFF_HAND)
    );

    @Override
    public Type<? extends SimPacket> type() {
        return TYPE;
    }

    public void handle(final ServerPacketContext ctx) {
        final ServerPlayer player = ctx.player();
        final Level level = ctx.level();

        final BlockPos parentRelative = this.parentPos().relative(this.parentFacing);
        final BlockPos childRelative = this.childPos().relative(this.childFacing);

        if (!player.canReach(childRelative, 4)) {
            return;
        }

        final ItemStack spring = player.getItemInHand(this.hand);
        final double distanceSquared = Sable.HELPER.distanceSquaredWithSubLevels(level, parentRelative.getCenter(), childRelative.getCenter());
        if (!(spring.getItem() instanceof SpringItem) || distanceSquared > (SpringItemHandler.MAX_LENGTH + 1) * (SpringItemHandler.MAX_LENGTH + 1)) {
            return;
        }

        if (!level.getBlockState(parentRelative).is(BlockTags.REPLACEABLE) || !level.getBlockState(childRelative).is(BlockTags.REPLACEABLE)) {
            return;
        }

        final SpringBlockEntity controllerSpring = this.addSpring(level, parentRelative, childRelative, this.parentFacing(), true, (float) distanceSquared);
        final SpringBlockEntity partnerSpring = this.addSpring(level, childRelative, parentRelative, this.childFacing(), false, (float) distanceSquared);

        if (controllerSpring == null || partnerSpring == null) {
            level.destroyBlock(parentRelative, true, player);
            level.destroyBlock(childRelative, true, player);
            return;
        }

        final double distance = Mth.clamp(Math.sqrt(distanceSquared) + 1, 1, SpringItemHandler.MAX_LENGTH);
        controllerSpring.setDesiredLength(distance);
        partnerSpring.setDesiredLength(distance);

        player.awardStat(Stats.ITEM_USED.get(spring.getItem()));
        if (!player.getAbilities().instabuild) {
            spring.shrink(1);
        }
    }

    private SpringBlockEntity addSpring(final Level level, final BlockPos placedPos, final BlockPos childPos, final Direction facing, final boolean controller, final float distance) {
        final BlockState newState = SimBlocks.SPRING.getDefaultState();

        if (level.setBlockAndUpdate(placedPos, newState.setValue(SpringBlock.FACING, facing))) {
            final SpringBlockEntity parentSpring = (SpringBlockEntity) level.getBlockEntity(placedPos);

            parentSpring.setController(controller);

            final SubLevel subLevel = Sable.HELPER.getContaining(level, childPos);
            parentSpring.setPartnerPos(childPos, subLevel != null ? subLevel.getUniqueId() : null);

            parentSpring.notifyUpdate();
            return parentSpring;
        }
        return null;
    }
}
