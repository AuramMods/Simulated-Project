package dev.simulated_team.simulated.registrate.simulated_tab;

import dev.simulated_team.simulated.Simulated;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.TextureAtlasHolder;
import net.minecraft.resources.ResourceLocation;

public final class SimGuiSprites extends TextureAtlasHolder {
    public static final SimGuiSprites INSTANCE = new SimGuiSprites();

    private SimGuiSprites() {
        super(Minecraft.getInstance().getTextureManager(), Simulated.path("textures/atlas/gui.png"), Simulated.path("gui"));
    }

    public TextureAtlasSprite sprite(final ResourceLocation id) {
        return this.getSprite(id);
    }
}
