package dev.eriksonn.aeronautics.plugin;

import net.minecraftforge.fml.loading.LoadingModList;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

import java.util.List;
import java.util.Set;

public class AeroMixinPlugin implements IMixinConfigPlugin {
    private boolean sodiumPresent;
    private boolean irisPresent;
    private boolean irisFlywheelPresent;
    private boolean modernFixPresent;

    @Override
    public void onLoad(final String mixinPackage) {
        this.sodiumPresent = LoadingModList.get().getModFileById("embeddium") != null;
        this.irisPresent = LoadingModList.get().getModFileById("oculus") != null;
        this.irisFlywheelPresent = LoadingModList.get().getModFileById("irisflw") != null;
        this.modernFixPresent = LoadingModList.get().getModFileById("modernfix") != null;
    }

    @Override
    public String getRefMapperConfig() {
        return null;
    }

    @Override
    public boolean shouldApplyMixin(final String targetClassName, final String mixinClassName) {
        if (mixinClassName.startsWith("dev.eriksonn.aeronautics.mixin.render.vanilla")) {
            return !this.sodiumPresent;
        }

        if (mixinClassName.startsWith("dev.eriksonn.aeronautics.mixin.render.sodium")) {
            return this.sodiumPresent;
        }

        if (mixinClassName.startsWith("dev.eriksonn.aeronautics.mixin.render.irisflw.")) {
            return this.irisPresent && this.irisFlywheelPresent;
        }

        if (mixinClassName.startsWith("dev.eriksonn.aeronautics.mixin.render.iris.")) {
            return this.irisPresent;
        }

        if (mixinClassName.startsWith("dev.eriksonn.aeronautics.mixin.render.modernfix.")) {
            return this.modernFixPresent;
        }

        return true;
    }

    @Override
    public void acceptTargets(final Set<String> myTargets, final Set<String> otherTargets) {
    }

    @Override
    public List<String> getMixins() {
        return null;
    }

    @Override
    public void preApply(final String targetClassName, final ClassNode targetClass, final String mixinClassName, final IMixinInfo mixinInfo) {

    }

    @Override
    public void postApply(final String targetClassName, final ClassNode targetClass, final String mixinClassName, final IMixinInfo mixinInfo) {

    }
}
