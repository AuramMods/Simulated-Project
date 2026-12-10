package dev.simulated_team.simulated.index;

import dev.simulated_team.simulated.service.SimEntityDataSerialization;
import net.minecraft.network.FriendlyByteBuf;
import dev.simulated_team.simulated.network.codec.PacketBufferCodecs;
import net.minecraft.network.syncher.EntityDataSerializer;
import net.minecraft.world.phys.Vec3;

public class SimEntityDataSerializers {

    public static final EntityDataSerializer<Vec3> VEC3 = EntityDataSerializer.simple(
            (FriendlyByteBuf buffer, Vec3 value) -> PacketBufferCodecs.VEC3.encode(buffer, value),
            PacketBufferCodecs.VEC3::decode);

    public static void register() {
        SimEntityDataSerialization.INSTANCE.registerDataSerializer("vec3", VEC3);
    }
}
