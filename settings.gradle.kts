pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = "simulated-project"

include("simulated:forge", "aeronautics:forge", "offroad:forge")
include("all-forge", "aeronautics-bundled")
