plugins { id("com.android.application"); id("org.jetbrains.kotlin.plugin.compose") }

// Only what the app reads: the steps, the words, the typefaces and the bird. Copied from ../shared on every build.
val shared = tasks.register<Sync>("shared") {
    from("../../shared") { include("*.json", "*.ttf", "landing.webp", "perched.webp") }
    into(layout.buildDirectory.dir("shared/shared"))
}

android {
    namespace = "com.terraformworks.otherworld"
    compileSdk = 36
    defaultConfig { applicationId = "com.terraformworks.otherworld"; minSdk = 26; targetSdk = 36; versionCode = 1; versionName = "0.1" }
    buildFeatures { compose = true }
    sourceSets["main"].assets.directories.add(layout.buildDirectory.dir("shared").get().asFile.path)
}
tasks.named("preBuild") { dependsOn(shared) }

dependencies {
    implementation(platform("androidx.compose:compose-bom:2025.12.00"))
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.activity:activity-compose:1.12.4")
}
