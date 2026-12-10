
package dev.eriksonn.aeronautics.content.particle;

import dev.ryanhcode.sable.api.particle.ParticleSubLevelKickable;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.*;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;

public class HotAirEmberParticle extends TextureSheetParticle implements ParticleSubLevelKickable {
    protected HotAirEmberParticle(final ClientLevel level, final double x, final double y, final double z, final double xSpeed, final double ySpeed, final double zSpeed) {
        super(level, x, y, z, xSpeed, ySpeed, zSpeed);
        this.quadSize = 1.0f / 16.0f / 2.0f;
        this.lifetime = 18;

        final float randomStrength = 0.1f;
        this.xd = (Math.random() * (double)2.0F - (double)1.0F) * (double) randomStrength;
        this.yd = (Math.random() * (double)2.0F - (double)1.0F) * (double) randomStrength;
        this.zd = (Math.random() * (double)2.0F - (double)1.0F) * (double) randomStrength;
        final double d0 = (Math.random() + Math.random() + (double)1.0F) * (double)0.15F;
        final double d1 = Math.sqrt(this.xd * this.xd + this.yd * this.yd + this.zd * this.zd);
        this.xd = this.xd / d1 * d0 * (double) randomStrength;
        this.yd = this.yd / d1 * d0 * (double) randomStrength + 0.1f;
        this.zd = this.zd / d1 * d0 * (double) randomStrength;

        this.xd *= xSpeed;
        this.yd *= ySpeed;
        this.zd *= zSpeed;
    }

    public ParticleRenderType getRenderType() {
        return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
    }


    @Override
    public void tick() {
      super.tick();
        final int fadeOutTicks = 2;
        this.alpha = 1.0f - (float) Mth.clamp(this.age - (this.lifetime - fadeOutTicks), 0, 1) / fadeOutTicks;

    }

    public int getLightColor(final float partialTick) {
        final BlockPos blockpos = BlockPos.containing(this.x, this.y, this.z);
        return this.level.isLoaded(blockpos) ? (LevelRenderer.getLightColor(this.level, blockpos) | (15 << 4)) : 0;
    }

    @Override
    public boolean sable$shouldKickFromTracking() {
        return false;
    }

    @Override
    public boolean sable$shouldCollideWithTrackingSubLevel() {
        return false;
    }

    public static class Factory implements ParticleProvider<HotAirEmberParticleData> {
        private final SpriteSet spriteSet;

        public Factory(final SpriteSet animatedSprite) {
            this.spriteSet = animatedSprite;
        }

        public Particle createParticle(final HotAirEmberParticleData data, final ClientLevel worldIn, final double x, final double y, final double z,
                                       final double xSpeed, final double ySpeed, final double zSpeed) {
            final HotAirEmberParticle particle = new HotAirEmberParticle(worldIn, x, y, z, xSpeed, ySpeed, zSpeed);
            particle.setSprite(this.spriteSet.get(data.isSoul ? 1 : 0, 1));
            return particle;
        }
    }
}
