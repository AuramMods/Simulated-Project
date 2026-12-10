package dev.eriksonn.aeronautics.neoforge.mixin;

import org.objectweb.asm.Opcodes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(targets = "foundry.veil.impl.client.imgui.VeilImGuiImpl", remap = false)
public abstract class VeilImGuiImplMixin {
    @Shadow
    public abstract void end();

    @Inject(method = "endFrame", at = @At(value = "FIELD",
            target = "Lfoundry/veil/impl/client/imgui/VeilImGuiImpl;beginLayer:I",
            opcode = Opcodes.GETFIELD), cancellable = true)
    private void aeronautics$endFrameScope(final CallbackInfo callback) {
        // Minecraft can render a loading frame inside a GLFW callback that already entered
        // ImGui. Balance this frame's begin() and leave the outer scope for the callback to close.
        this.end();
        callback.cancel();
    }
}
