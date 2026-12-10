![banner](./images/banner.png)

AuramMods develops the Minecraft 1.20.1 Forge port on `main`. The [Auram port campaign](docs/AURAM_PORT_PLAN.md) lists the pack versions, implementation milestones, and flight tests. The [1.21 branch](https://github.com/AuramMods/Simulated-Project/tree/1.21) preserves the NeoForge 1.21.1 source for reference.

## Build for Forge 1.20.1

Install JDK 17 for the mod and JDK 21 for the Minecraft mapping tools. Build the pinned Sable dependency, then build the bundle.

```sh
./scripts/build-sable-forge
./gradlew :aeronautics-bundled:build
```

The production bundle goes in `aeronautics-bundled/build/libs`. For development, run `./gradlew :all-forge:runClient` or `./gradlew :all-forge:runServer`.

<div>
    <h1 align="center" style="display: block; margin-bottom: 10px;">The Simulated Project
        <div>
            <a href="https://discord.gg/createaeronautics">
                <img alt="Discord" src="https://img.shields.io/discord/937435293294919690?logo=Discord&logoColor=1C1C1C&label=%20&labelColor=5865F2&color=2C2C2C">
            </a>
            <a href="https://modrinth.com/project/create-aeronautics">
                <img src="https://img.shields.io/modrinth/dt/create-aeronautics?logo=modrinth&amp;label=&amp;suffix=%20&amp;style=flat&amp;color=242629&amp;labelColor=5CA424&amp;logoColor=1C1C1C" alt="Modrinth Download"/>
            </a>
            <a href="https://www.curseforge.com/minecraft/mc-mods/create-aeronautics">
                <img src="https://img.shields.io/curseforge/dt/676721?logo=curseforge&amp;label=&amp;suffix=%20&amp;style=flat&amp;color=242629&amp;labelColor=F16436&amp;logoColor=1C1C1C" alt="CurseForge Download"/>
            </a>
        </div>
    </h1>
    <p>
        A suite of mods extending Create with physics-based contraptions. Our aim with these mods is to provide a cohesive and seamless way to interact with physics objects in Minecraft. Planes, cars, and weird insect machines are all made fully possible using Create Simulated!
        
Crowdin: https://crowdin.com/project/create-aeronautics
    </p>
    <h1></h1>
    <div>
        <img src="./images/simulated_banner.png">
        <div align="center">
            <p>
                Simulated is the core of the project. It provides assembly, redstone components, and all tools necessary for interacting with simulated contraptions.
            </p>
        </div>
        <h1></h1>
        <img src="./images/aeronautics_banner.png">
        <div align="center">
            <p>
                Aeronautics enables all manner of flying contraptions with hot air, propellers, and magic floating rocks.
            </p>
        </div>
        <h1></h1>
        <img src="./images/offroad_banner.png">
        <div align="center">
            <p>
                Offroad allows you to put almost anything that looks like a wheel to use in making land vehicles.
            </p>
        </div>
        <h1></h1>
    </div>
    <div align="center">
        <a href="https://github.com/ryanhcode/sable">
            <img alt="powered by sable" src="./images/sable_512h.png" width="250">
        </a>
    </div>
</div>
