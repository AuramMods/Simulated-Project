package dev.simulated_team.simulated.mixin.end_sea;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.blaze3d.preprocessor.GlslPreprocessor;
import com.mojang.blaze3d.shaders.Program;
import dev.simulated_team.simulated.content.end_sea.EndSeaFadeTransformer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

import java.util.List;

@Mixin(Program.class)
public class ProgramMixin {
    @WrapOperation(method = "compileShaderInternal", at = @At(value = "INVOKE",
            target = "Lcom/mojang/blaze3d/preprocessor/GlslPreprocessor;process(Ljava/lang/String;)Ljava/util/List;"))
    private static List<String> simulated$applyEndSeaFade(final GlslPreprocessor preprocessor, final String source,
                                                           final Operation<List<String>> original,
                                                           @Local(argsOnly = true) final Program.Type type,
                                                           @Local(argsOnly = true, ordinal = 0) final String name) {
        final String patched = type == Program.Type.VERTEX ? EndSeaFadeTransformer.apply(name, source) : source;
        return original.call(preprocessor, patched);
    }
}
