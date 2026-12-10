package dev.eriksonn.aeronautics.index;

import com.simibubi.create.AllItems;
import dev.simulated_team.simulated.registrate.SimulatedRegistrate;
import com.tterrag.registrate.providers.RegistrateRecipeProvider;
import com.tterrag.registrate.util.entry.ItemEntry;
import dev.eriksonn.aeronautics.Aeronautics;
import dev.eriksonn.aeronautics.content.items.AviatorsGogglesItem;
import net.minecraft.data.recipes.RecipeCategory;
import net.minecraft.data.recipes.ShapelessRecipeBuilder;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.RecordItem;

public class AeroItems {
	private static final SimulatedRegistrate REGISTRATE = Aeronautics.getRegistrate();

	public static final ItemEntry<AviatorsGogglesItem> AVIATORS_GOGGLES = REGISTRATE
					.item("aviators_goggles", AviatorsGogglesItem::new)
					.lang("Aviator's Goggles")
					.recipe((c, p) -> ShapelessRecipeBuilder.shapeless(RecipeCategory.MISC, c.get(), 1)
							.requires(AeroTags.ItemTags.LEATHERS)
							.requires(AllItems.GOGGLES)
							.unlockedBy("has_ingredient", RegistrateRecipeProvider.has(AllItems.GOGGLES))
							.save(p))
					.tag(AeroTags.ItemTags.ARMORS)
					.tag(AeroTags.ItemTags.HEAD_ARMOR)
					.tag(ItemTags.FREEZE_IMMUNE_WEARABLES)
					.register();

	public static final ItemEntry<RecordItem> MUSIC_DISC_CLOUD_SKIPPER =
			REGISTRATE.item("music_disc_cloud_skipper", properties ->
					new RecordItem(12, AeroSoundEvents.MUSIC_DISC_CLOUD_SKIPPER::event, properties, 4500))
					.properties(properties -> properties.stacksTo(1).rarity(Rarity.RARE))
					.tag(AeroTags.ItemTags.MUSIC_DISCS)
					.lang("Music Disc")
					.register();

	public static final ItemEntry<Item> ENDSTONE_POWDER = REGISTRATE.item("end_stone_powder", Item::new).register();

	public static void init() {}
}
