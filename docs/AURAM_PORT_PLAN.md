# Port Create Aeronautics to Auram

`main` is the development branch for Auram's Minecraft 1.20.1 Forge port. The starting source still builds for NeoForge 1.21.1. Use the [1.21 reference branch](https://github.com/AuramMods/Simulated-Project/tree/1.21) to compare gameplay, data formats, and rendering as the port progresses.

The first playable milestone is a player assembling a Create contraption, lifting it with a heated balloon, steering it with a propeller, and recovering its blocks after a server restart. The release target is that same flight in the full Auram pack with AuramBliss enabled and another player watching. Keep the existing mod IDs so recipes, worlds, and pack scripts can address the same content.

## Build against Auram's installed versions

These pins come from Auram pack revision 1478. Prism's `mmc-pack.json` identifies the loader. The installed Create manifest, its nested jars, and Forge's `minecraft/logs/debug.log` identify the libraries that actually load.

| Component | 1.21 reference | Auram target |
| --- | --- | --- |
| Minecraft, loader, Java | 1.21.1, NeoForge 21.1.247, Java 21 | 1.20.1, Forge 47.4.10, Java 17. Prism used 17.0.15. |
| Create | 6.0.10-280 | Compile against `com.simibubi.create:create-1.20.1:6.0.8-289:slim`. Test with the pack's `create-1.20.1-6.0.8.jar`. Both manifests name Git commit `1a1a9a2819b4f89f78caec41b55ed8cb222fa24b`. |
| Flywheel and Ponder | 1.0.6 and 1.0.81 | Create supplies Flywheel Forge 1.0.5 and Ponder Forge 1.0.91. Use the copies Forge resolves. |
| Registrate | MC1.21-1.3.0+67 | Create embeds MC1.20-1.3.3. Other Auram mods embed MC1.20-1.3.11, which Forge selected in the full pack. Exercise registration in both profiles. |
| Client renderer | Sodium 0.6.13 and Iris 1.8.12 APIs | Embeddium 0.3.31 and Oculus 1.8.0. Oculus reports `Using shaderpack: AuramBliss`. |
| Physics and effects | Sable 2.0.4-37, Sable Companion 1.6.0, Veil 4.3.2 | The inspected instance contains no Sable or Veil mod. Start with the Forge candidate below and its Veil 1.0.0.296 dependency. |

AuramCore 1.0.319 includes `WindmillWeatherMixin`, `DeployerWorkMixin`, `PressWorkMixin`, and `DeferTitleShaderPipelineMixin`. Keep AuramCore in the first pack-specific client. Use the instance's own configs and shaderpack. Keep AuramAdapt 3.0.4, AuramLaunchEarly 1.0.227, and `auramphoton-compat` in the full-pack copy.

## Establish a moving sub-level on Forge

1. Build the unofficial Sable `2.0.5-port.1` candidate from the pinned revision. It targets Forge 47.4.10, Create 6.0.8-289, Flywheel 1.0.5, and Java 17. Its Forge build includes Companion and Rapier sources. Record the production artifact and the Veil runtime it uses so another developer can reproduce the test. [Sable candidate and build notes](https://github.com/DieuDeGlace/sable-1.20.1-ChatGPT/tree/ca2b6453cdd98f38c486a8cde2e0ef4fd2fc1d90)
2. Launch a Forge client and a dedicated server with the candidate. Create a sub-level, move it, collide with terrain, save, restart, and rejoin. Run the native physics path on the Auram client platform and the intended server platform. Record which native library loaded and whether the body survived the restart.
3. Compare the candidate's methods with the calls in `SimAssemblyHelper` and `PropellerActorBehaviour`. The former reads Sable plot chunks and moves glued blocks. The latter applies propeller behavior to a physics body. Port any missing methods at those call sites or in the physics dependency. Repeat the moving-body test after each change.
4. Repeat the client test with Auram's EntityCulling 1.9.5. The candidate lists EntityCulling as incompatible. Watch the moving body and its block entities from behind a wall, then reveal them and ride the body. If it fails, repeat with only EntityCulling toggled in the test copy. Record the actual failure and fix or narrow the interaction before declaring full-pack support.

### Dedicated-server baseline

On Apple Silicon, the Sable `2.0.5-port.1` jar built from the pinned source loaded its ARM64 Rapier library on Forge 47.4.10 under Java 17.0.17. The server used Auram's Create 6.0.8 jar and Veil 1.0.0.296. In a disposable world, place an obsidian platform at Y=64 and assemble a 2×2×2 stone body from Y=75 with `sable assemble area`. Use `sable forceload add @e` to keep the body loaded. Run `sable info @e` before and after `save-all flush`, shutdown, and restart. The test preserved body UUID `d2f6c30a-5579-4788-a344-72a730adf3b9`, mass 16.0, and resting Y=65.9974. The Sable jar tested had SHA-256 `6be1184f6db8e7f901a12f9041d4918536e34a09ed43fe49176f303a0c5ddf29`.

### Forge bundle smoke test

The reobfuscated bundle started on Forge 47.4.10 with Auram's installed Create 6.0.8 jar, the Sable jar above, and `Veil-forge-1.20.1-1.0.0.296-slim.jar`. Veil Slim has SHA-256 `296c693c659a81b9baa0c778d29a5ab89c56bbb46b5245a3bc2213bd0485f492`. Sable supplies Molang Compiler 3.1.1.19 and MixinExtras 0.5.3 through Forge Jar-in-Jar. The full Veil artifact also contains Molang classes, which causes a split-package error with this Sable build.

The Forge GameTest run passed both analog transmission cases, the torsion spring case, and the swivel bearing case. In a separate dedicated world, an 11×11×11 hollow white envelope with a floor vent, an adjustable burner at redstone signal 15, and a chest holding 17 iron ingots lifted from Y=71.30 to Y=307.98. After `save-all flush` and restart, Sable reported the same craft UUID and mass. The chest still held 17 ingots. Opening a hole in the roof brought the craft back to its platform at Y=71.29 with the inventory intact. This fixture covers lift, persistence, and loss of lift. The flight and renderer cases below still need gameplay checks in Auram.

On the same server, a 4×5 oak chassis used four Offroad tire mounts and four Create creative motors at 32 RPM. The chassis kept its UUID, tire stacks, and shaft speed through `save-all flush` and restart. It crossed a one-block rise on a stone road, moving from Z=112.50 to Z=190.05 in seven seconds. Run this fixture again with player-controlled steering and the full pack.

The four original Offroad tire meshes rendered in the hotbar and on wheel mounts in the reduced Forge client. That run loaded EntityCulling 1.9.5 and selected `flywheel:instancing` with shaders disabled. [Tire models](https://github.com/AuramMods/Simulated-Project/commit/f9e45c1)

### Full-pack assembly

Two clients joined the copied Auram pack and authenticated over Sable UDP. Leaves Be Gone 8.0.0 initially threw as Sable registered the first plot chunk. Its random block tick container was missing because Sable used the full `LevelChunk` constructor. After initializing the container at Sable's server plot registration, the same physics assembler moved a 184.75-mass craft into a four-chunk plot. The assembled chest retained 17 iron ingots. The ground press converted an iron ingot into an iron sheet with the craft assembled. [Plot chunk fix](https://github.com/AuramMods/Simulated-Project/commit/abd3121)

## Port the loader and gameplay in dependency order

| Work | Implementation | Demonstrate it |
| --- | --- | --- |
| Forge build and discovery | Replace the NeoForge conventions in `buildSrc`, the loader projects in `settings.gradle.kts`, and the runs in `all-neoforge`. Use a Java 17 toolchain and Forge 1.20.1 mappings. Convert loader metadata to `META-INF/mods.toml`, register mixin configs and refmaps, and remap the access transformers against the target classes. | Produce a reobfuscated jar from a clean checkout. Launch it through Forge on a dedicated server and in Prism. Check which mod IDs Forge discovers in the production jar. |
| Simulated | Start with registration, the platform services, capabilities, and events in `simulated/neoforge`. Replace 1.21 data components with namespaced item NBT and port packet codecs to Forge 1.20.1 buffers and channels. Preserve packet direction, game-thread handling, and server-side validation in actions such as `PhysicsStaffActionPacket`. | Run the existing `ExtraKineticsTest` structures for the analog transmission, torsion spring, and swivel bearing. Assemble and disassemble a glued bearing with an inventory. Compare its stacks, orientation, and kinetic speed before and after. |
| Aeronautics | Port balloon enclosure detection and `BalloonLevelSavedData`, then burners, propeller bearings, thrust, and controls. Adapt the Create 6.0.10 injection points to 6.0.8 using the target method descriptors. | Build the flight described above. Open the envelope and observe lost lift. Cross a chunk boundary, reconnect a second player, restart while assembled, land, and disassemble. Check for missing or duplicated blocks and disagreement between clients. |
| Resources and integrations | Regenerate 1.20.1 recipes, loot, tags, structure paths, and pack metadata from each module's data providers. Port the Ponder scenes to 1.0.91 and optional JEI integration to Auram's 15.20.0.129. Keep optional client classes out of server startup. | Run a datapack reload, craft a burner, look up its recipe in JEI, and play a Ponder scene. Run the same recipe on the dedicated server. |
| Offroad and packaging | The existing `aeronautics-bundled` jar nests Simulated, Aeronautics, and Offroad. Bring up Offroad's wheel mount after flight works. Package the three Forge modules once and keep Create's runtime libraries external to the bundle. | Drive over a block with a mounted wheel, reload the vehicle, and inspect the released jar's mod list. Repeat the flight test using that exact bundle. |

## Test shaders and Flywheel in the pack

Use a copy of the Prism instance with a disposable world. Keep one craft with exposed gears, a propeller bearing, translucent levitite, and a block-entity inventory. Use the same craft, camera position, and weather for each run.

| Profile | Load | What to observe |
| --- | --- | --- |
| Minimal Forge | Create from Auram, its nested dependencies, Sable, Veil, and the port | Establish server physics and a visible craft with shaders off. |
| Auram renderer | Add AuramCore, Embeddium, Oculus, their required dependencies, and AuramBliss. Start with the pack's `flywheel-client.toml`. | Toggle shaders in-world and reload them while the craft moves. Compare terrain, rotating parts, levitite, shadows, and first-person rendering. Record the effective Flywheel backend. |
| Requested Flywheel patch | Repeat the same scene with `oculus-flywheel-compat-Forge-2.0.3.jar` (`irisflw`) in the test copy. This client-side Create 6 candidate was absent from the inspected pack. [Patch release](https://modrinth.com/mod/iris-flw-compat/version/dE1A45cG) | Capture a run with instancing active on supported hardware and a run with Flywheel off. Record the backend actually selected for each. A fallback leaves the instanced path untested. |
| Full Auram | Use the copied pack's complete mod set, AuramCore settings, resource packs, and AuramBliss. Run the stock renderer configuration and repeat with the requested patch. Connect two clients to the matching Auram server. | Run the flight, inventory, save, and restart tests. Operate a Create deployer or press on the ground while the craft moves. Confirm existing pack behavior, shadows, and animation after landing and reconnecting. |

The pack requests Flywheel's `DEFAULT` backend. Its existing log records `flywheel:indirect` falling back to `flywheel:off` with AuramBliss. Keep that log as the comparison for the stock profile. A shader-enabled screenshot alone cannot establish that Flywheel instancing worked.

The stock copy at pack commit `4c367f8c` reported 647 loaded mod entries, entered a disposable world with AuramBliss, and reproduced the `flywheel:off` fallback. In the smaller renderer profile with IrisFLW 2.0.3, the Oculus linker reported four shadow-program attribute conflicts before the port applied the patch's existing lightmap-coordinate rewrite to shadow shaders. With the fix, the same scene linked the IrisFLW main and shadow variants for rotating and oriented models.

Start renderer debugging in `AeroMixinPlugin`, `SodiumWorldRendererMixin`, and `WorldRenderingPhaseMixin`. The reference targets `net.caffeinemc.mods.sodium`. Auram's Embeddium jar contains `me.jellysquid.mods.sodium.client.render.SodiumWorldRenderer`. Inspect the actual draw methods and injection order with Sable and Oculus. Compare the main and shadow passes when rendering a moving body. Keep the vanilla path usable for diagnosis.

## Deliver the Auram build

Record the fork commit, pack revision, dependency jar hashes, effective shaderpack and backend, client and server logs, and the save used for the restart test. Compare frame times and server tick times on the same flight route against the copied pack before adding the port.

Update the inherited game-test workflow to run Forge on Java 17. Route release artifacts to AuramMods. The reference bundle's `publishMods` targets the original project's CurseForge, Modrinth, and Discord destinations. Keep the MIT code notices, account for Sable's separate PolyForm Shield terms, and use cleared or replacement assets for pack distribution. The three modules' `common/src/main/resources/assets` trees have a separate all-rights-reserved license. [Fork license](../LICENSE.md) · [Sable candidate license](https://github.com/DieuDeGlace/sable-1.20.1-ChatGPT/blob/ca2b6453cdd98f38c486a8cde2e0ef4fd2fc1d90/LICENSE.md)

### Runtime dependency pins

Auram revision 1491 uses Forge 47.4.10, Create 6.0.8, Flywheel 1.0.5, Ponder 1.0.91, and AuramCore 1.0.323. The Aeronautics bundle contains Simulated, Aeronautics, and Offroad. Keep the following jars alongside the bundle.

| Jar | Install on | SHA-256 |
| --- | --- | --- |
| `sable-forge-1.20.1-2.0.5-port.1.jar` | Client and server | `6be1184f6db8e7f901a12f9041d4918536e34a09ed43fe49176f303a0c5ddf29` |
| `Veil-forge-1.20.1-1.0.0.296-slim.jar` | Client and server | `296c693c659a81b9baa0c778d29a5ab89c56bbb46b5245a3bc2213bd0485f492` |
| `oculus-flywheel-compat-Forge-2.0.3.jar` | Client | `f66f523553a14b07965f007c11dcb8624d4117025e4ce1ffd470171c6fda340e` |

- Build Sable with [`scripts/build-sable-forge`](../scripts/build-sable-forge). The script checks out the pinned Forge backport and prints the location of its reobfuscated jar. The archive contains Sable's PolyForm Shield license and the notices for Companion, Rapier, and other bundled dependencies. [Pinned source](https://github.com/DieuDeGlace/sable-1.20.1-ChatGPT/tree/ca2b6453cdd98f38c486a8cde2e0ef4fd2fc1d90)
- Use the Slim Veil artifact with Sable's nested Molang Compiler. The Veil artifact includes its LGPL 3.0 license. [Veil Slim jar](https://maven.blamejared.com/foundry/veil/Veil-forge-1.20.1/1.0.0.296/Veil-forge-1.20.1-1.0.0.296-slim.jar) · [Veil source archive](https://maven.blamejared.com/foundry/veil/Veil-forge-1.20.1/1.0.0.296/Veil-forge-1.20.1-1.0.0.296-sources.jar)
- Use the Oculus Flywheel compatibility patch for shader-enabled instancing with AuramBliss. The 2.0.3 Forge metadata identifies its MIT license. [IrisFLW release](https://modrinth.com/mod/iris-flw-compat/version/dE1A45cG) · [IrisFLW source and license](https://github.com/leon-o/iris-flw-compat)

### Rider motion under lag

Current source builds use Sable `2.0.5-port.1-auram.1`. The [build script](../scripts/build-sable-forge) applies the [Auram Sable patch](../gradle/sable-auram.patch) to the same pinned source. Install the resulting Sable jar alongside the Aeronautics bundle built against it on both client and server.

Forge ticks the server player in the world and separately runs the connection tick. Applying the same platform motion in both ticks lifted a stationary rider off the server-side deck until the next position packet. The patch keeps platform motion in the world tick. The client uses the reported server tick intervals to maintain its interpolation delay and can predict up to one tick of aircraft motion between updates.
