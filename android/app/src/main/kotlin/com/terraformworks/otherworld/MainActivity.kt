package com.terraformworks.otherworld

import android.graphics.Color as AndroidColor
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.SizeTransform
import androidx.compose.animation.core.*
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.text.BasicText
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.graphics.vector.PathParser
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*
import kotlin.math.min

class MainActivity : ComponentActivity() {
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        enableEdgeToEdge(SystemBarStyle.light(AndroidColor.TRANSPARENT, AndroidColor.TRANSPARENT), SystemBarStyle.light(AndroidColor.TRANSPARENT, AndroidColor.TRANSPARENT))
        val flow = Flow(this); val answers = Answers(this, flow)
        val still = Settings.Global.getFloat(contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) == 0f
        setContent { FrontDoor(flow, answers, still) }
    }
}

private val Ink = Color(0xFF0C1721); private val Muted = Color(0xFF536475); private val Hair = Color(0x30122337); private val Sky = Color(0xFFE5F2FC)
private val Gentle = CubicBezierEasing(.2f, .75f, .25f, 1f)

@Composable private fun serif(size: Int): TextStyle {
    val assets = LocalContext.current.assets
    return remember(size) { TextStyle(Ink, size.sp, fontFamily = FontFamily(Font("shared/OtherworldSerif-Regular.ttf", assets)), letterSpacing = (-0.018).em, lineHeight = 1.1.em) }
}
@Composable private fun sans(size: Int, weight: FontWeight = FontWeight.Normal, color: Color = Ink): TextStyle {
    val assets = LocalContext.current.assets
    val family = remember { FontFamily(Font("shared/OtherworldSans-Regular.ttf", assets, FontWeight.Normal), Font("shared/OtherworldSans-Medium.ttf", assets, FontWeight.Medium), Font("shared/OtherworldSans-Semibold.ttf", assets, FontWeight.SemiBold)) }
    return TextStyle(color, size.sp, weight, fontFamily = family, letterSpacing = (-0.015).em, lineHeight = 1.4.em)
}

@Composable private fun FrontDoor(flow: Flow, answers: Answers, still: Boolean) {
    val path = answers.path; val near = min(path.size, 3)
    BackHandler(path.isNotEmpty()) { answers.back() }
    val sky by animateFloatAsState(near * .22f, tween(1200), label = "sky")
    BoxWithConstraints(Modifier.fillMaxSize().background(Brush.verticalGradient(0f to Color.White, .5f to Color.White, 1f to Sky)).background(Sky.copy(alpha = sky))) {
        val wide = maxWidth >= 760.dp; val side = if (wide) (maxWidth * .065f).coerceIn(44.dp, 96.dp) else 24.dp
        // One wire runs off the edge of the page and never moves. Beside the bird, the words sit above it and the choices hang below.
        // With less room, the wire goes above the words.
        val beside = maxWidth > 1080.dp; val full = maxHeight; val landing = rememberLanding(still)
        val size = if (beside) 700.dp else if (wide) (full * .6f).coerceIn(330.dp, 600.dp) else (full * .56f).coerceIn(330.dp, 470.dp)
        val perch = if (beside) (maxWidth * .23f).coerceIn(220.dp, 400.dp) else maxWidth * .38f
        Column(Modifier.fillMaxSize().safeDrawingPadding()) {
            Row(Modifier.fillMaxWidth().height(72.dp).padding(horizontal = side), verticalAlignment = Alignment.CenterVertically) {
                if (path.isNotEmpty()) Box(Modifier.offset(x = (-14).dp).size(48.dp).clip(CircleShape).clickable(role = Role.Button) { answers.back() }.semantics { contentDescription = flow.back }, Alignment.Center) { Glyph("M15 5l-7 7 7 7") }
                Row(Modifier.clearAndSetSemantics { contentDescription = "Otherworld" }, Arrangement.spacedBy(10.dp), Alignment.CenterVertically) { Flock(); BasicText("Otherworld", style = sans(19, FontWeight.SemiBold).copy(letterSpacing = (-0.04).em)) }
            }
            BoxWithConstraints(Modifier.weight(1f)) {
                val room = maxHeight
                val wire = @Composable { Perch(landing, size, maxWidth - perch, side) }
                Column(Modifier.fillMaxSize().reachUp(full).verticalScroll(rememberScrollState()).heightIn(min = room).padding(bottom = if (wide) 56.dp else ((full - 640.dp) * .45f).coerceAtLeast(20.dp))) {   // thumb level: the taller the phone, the further off the bottom
                    if (!beside) { Spacer(Modifier.height(full * if (wide) .26f else .18f)); wire(); Spacer(Modifier.weight(1f)) }
                    Swap(path, still, Alignment.BottomStart, Modifier.fillMaxWidth().heightIn(min = if (beside) (full * .5f - 72.dp).coerceAtLeast(0.dp) else 0.dp)) { at ->
                        Say(flow.walk(at).first, wide, Modifier.padding(horizontal = side).padding(top = if (beside) 0.dp else if (wide) 84.dp else 64.dp))
                    }
                    if (beside) wire()
                    Swap(path, still, Alignment.TopStart, Modifier.fillMaxWidth()) { at -> Pick(flow.walk(at).first, flow.again, !beside, Modifier.padding(horizontal = side), answers::choose, answers::again) }
                }
            }
        }
    }
}

/** Lets the bird fly in above the words instead of being cut off where they start to scroll. */
private fun Modifier.reachUp(by: Dp) = clip(object : Shape {
    override fun createOutline(size: Size, layoutDirection: LayoutDirection, density: Density) = Outline.Rectangle(Rect(0f, -with(density) { by.toPx() }, size.width, size.height + with(density) { by.toPx() }))
})

@Composable private fun Swap(path: List<String>, still: Boolean, sit: Alignment, modifier: Modifier, content: @Composable (List<String>) -> Unit) =
    AnimatedContent(path, modifier, contentAlignment = sit, label = "step", transitionSpec = {
        (if (still) fadeIn(snap()) togetherWith fadeOut(snap()) else (fadeIn(tween(700, easing = Gentle)) + slideInVertically(tween(700, easing = Gentle)) { 48 }) togetherWith fadeOut(tween(200))) using SizeTransform(clip = false) { _, _ -> snap() }
    }) { content(it) }

@Composable private fun Say(step: Step, wide: Boolean, modifier: Modifier) = Column(modifier.padding(bottom = if (wide) 34.dp else 28.dp)) {
    BasicText(step.title, Modifier.widthIn(max = 620.dp).semantics { heading(); liveRegion = LiveRegionMode.Polite }, serif(if (wide) 56 else 40))
    step.body?.let { BasicText(it, Modifier.padding(top = 16.dp).widthIn(max = 440.dp), sans(18, color = Muted)) }
}

@Composable private fun Pick(step: Step, again: String, lined: Boolean, modifier: Modifier, choose: (String) -> Unit, startOver: () -> Unit) = Column(modifier) {
    if (step.choices.isEmpty()) Box(Modifier.padding(top = if (lined) 4.dp else 32.dp).clip(CircleShape).background(Color.White).border(1.dp, Ink.copy(alpha = .3f), CircleShape).clickable(role = Role.Button, onClick = startOver).heightIn(min = 52.dp).padding(horizontal = 26.dp), Alignment.Center) { BasicText(again, style = sans(17, FontWeight.Medium)) }
    else Column(Modifier.widthIn(max = 560.dp)) {
        if (lined) Line()
        step.choices.forEach { c ->
            Row(Modifier.fillMaxWidth().clickable(role = Role.Button) { choose(c.id) }.padding(vertical = 18.dp), Arrangement.spacedBy(16.dp), Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) { BasicText(c.title, style = sans(21, FontWeight.Medium)); c.note?.let { BasicText(it, style = sans(16, color = Muted)) } }
                Glyph("M5 12h14M13 6l6 6-6 6")
            }
            Line()
        }
    }
    step.foot?.let { BasicText(it, Modifier.padding(top = 16.dp), sans(15, color = Muted)) }
}
@Composable private fun Line() = Box(Modifier.fillMaxWidth().height(1.dp).background(Hair))

@Composable private fun Glyph(d: String) {
    val p = remember(d) { PathParser().parsePathString(d).toPath() }
    Canvas(Modifier.size(22.dp)) { scale(size.width / 24, pivot = androidx.compose.ui.geometry.Offset.Zero) { drawPath(p, Ink, style = Stroke(1.7f, cap = StrokeCap.Round, join = StrokeJoin.Round)) } }
}
/** The Flock, from design/identity/flock-small.svg. */
@Composable private fun Flock() {
    val p = remember { PathParser().parsePathString("M0 30Q16 30 23 41Q30 35 46 37Q30 46 20 59Q12 41 0 30Z M49 16Q63 13 75 21Q82 11 100 8Q86 21 78 38Q65 23 49 16Z M29 65Q47 61 61 69Q72 54 94 53Q78 66 66 93Q49 75 29 65Z").toPath() }
    Canvas(Modifier.size(30.dp)) { scale(size.width / 100, pivot = androidx.compose.ui.geometry.Offset.Zero) { drawPath(p, Ink) } }
}
